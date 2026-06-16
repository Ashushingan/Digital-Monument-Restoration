import time
import numpy as np
from PIL import Image
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

# Shared pipeline steps
from app.pipeline.preprocessor import preprocess
from app.pipeline.controlnet import get_control_image
from app.pipeline.inpainter import inpaint
from app.pipeline.postprocessor import postprocess
from app.utils.metrics import compute_confidence
from app.services.cloudinary_service import upload_mask, upload_restored
from app.utils.logger import get_logger

# Monument-mode pipeline steps
from app.pipeline.damage_detector import detect_damage
from app.pipeline.symmetry import apply_symmetry
from app.pipeline.style_classifier import classify_style
from app.pipeline.prompt_engine import generate_prompt

# Object demo-mode pipeline steps
from app.pipeline.object_restore import (
    analyze_object_damage,
    bbox_to_mask,
    get_object_negative_prompt,
)

from app.config import get_settings

logger = get_logger(__name__)
router = APIRouter()


class RestoreRequest(BaseModel):
    image_url: str
    job_id: str
    # Object demo-mode fields (optional — absent → monument mode)
    object_type: Optional[str] = None
    damage_hint: Optional[str] = None


class RestoreResponse(BaseModel):
    mask_url: str
    restored_url: str
    style: str
    confidence: float


# ──────────────────────────────────────────────────────────────
# Shared endpoint — auto-routes to monument or object pipeline
# ──────────────────────────────────────────────────────────────

@router.post("/restore", response_model=RestoreResponse)
async def restore_monument(request: RestoreRequest):
    """
    Unified restoration endpoint.

    • If object_type is provided  →  Object Demo Mode (Gemini Vision + SD)
    • Otherwise                   →  Monument Mode   (CV + CLIP + SD)
    """
    start_time = time.time()
    job_id = request.job_id
    is_object_mode = bool(request.object_type)

    mode_label = "OBJECT DEMO" if is_object_mode else "MONUMENT"
    logger.info(f"═══ Starting [{mode_label}] restoration pipeline: {job_id} ═══")

    try:
        # ── Step 1-2: Preprocess (shared) ─────────────────────
        logger.info("[1/9] Preprocessing image...")
        pil_image, image_array = await preprocess(request.image_url)
        logger.info(f"  ✓ Image loaded: {image_array.shape}")

        settings = get_settings()

        if is_object_mode:
            result = await _run_object_pipeline(
                pil_image, image_array, request, settings, job_id
            )
        else:
            result = await _run_monument_pipeline(
                pil_image, image_array, request, settings, job_id
            )

        elapsed = time.time() - start_time
        logger.info(f"═══ Pipeline complete: {elapsed:.1f}s ═══")
        return result

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Pipeline failed after {elapsed:.1f}s: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────────────────────────────────────────────────
# OBJECT DEMO MODE
# ──────────────────────────────────────────────────────────────

async def _run_object_pipeline(pil_image, image_array, request, settings, job_id):
    object_type = request.object_type
    damage_hint = request.damage_hint or "damaged or missing part"

    # ── Step 2: Gemini Vision damage localisation ──────────────
    logger.info("[2/9] Analysing damage with Gemini Vision...")
    logger.info(f"  Object: '{object_type}'")
    logger.info(f"  Damage: '{damage_hint}'")
    bbox, positive_prompt = analyze_object_damage(pil_image, object_type, damage_hint)
    logger.info("  ✓ Damage localised, restoration prompt generated")

    # ── Step 3: Build inpainting mask from bbox ────────────────
    logger.info("[3/9] Building inpainting mask from bounding box...")
    damage_mask = bbox_to_mask(bbox, settings.image_size)
    damage_pct = np.sum(damage_mask > 0) / damage_mask.size * 100
    logger.info(f"  ✓ Mask created: {damage_pct:.1f}% of image")

    # ── Step 4: ControlNet conditioning ───────────────────────
    logger.info("[4/9] Generating ControlNet edge map...")
    control_image = get_control_image(image_array)
    logger.info("  ✓ Control image ready")

    # ── Step 5: SD Inpainting ──────────────────────────────────
    logger.info("[5/9] Running Stable Diffusion inpainting...")
    logger.info(f"  Prompt: {positive_prompt[:80]}...")
    negative_prompt = get_object_negative_prompt()
    restored_pil = inpaint(
        pil_image, damage_mask, positive_prompt, negative_prompt, control_image
    )
    logger.info("  ✓ Inpainting complete")

    # ── Step 6: Post-processing ────────────────────────────────
    logger.info("[6/9] Post-processing (blend + colour harmonise)...")
    restored_array = np.array(restored_pil)
    final_image = postprocess(image_array, restored_array, damage_mask)
    logger.info("  ✓ Post-processing complete")

    # ── Step 7: Confidence score ───────────────────────────────
    logger.info("[7/9] Computing confidence score...")
    final_array = np.array(final_image)
    confidence = compute_confidence(image_array, final_array)
    logger.info(f"  ✓ Confidence: {confidence:.3f}")

    # ── Step 8: Upload results ─────────────────────────────────
    logger.info("[8/9] Uploading results to Cloudinary...")
    mask_pil = Image.fromarray(damage_mask).convert("L")
    mask_url = upload_mask(mask_pil, job_id)
    restored_url = upload_restored(final_image, job_id)
    logger.info("  ✓ Results uploaded")

    # Style label for the result page
    style_label = f"{object_type} (Object Restoration)"

    logger.info(f"[9/9] Object pipeline complete — style: '{style_label}'")
    return RestoreResponse(
        mask_url=mask_url,
        restored_url=restored_url,
        style=style_label,
        confidence=confidence,
    )


# ──────────────────────────────────────────────────────────────
# MONUMENT MODE  (unchanged logic, just restructured)
# ──────────────────────────────────────────────────────────────

async def _run_monument_pipeline(pil_image, image_array, request, settings, job_id):

    # ── Step 2: Damage Detection ───────────────────────────────
    logger.info("[2/10] Detecting damage...")
    damage_mask = detect_damage(image_array)
    damage_pct = np.sum(damage_mask > 0) / damage_mask.size * 100
    logger.info(f"  ✓ Damage detected: {damage_pct:.1f}%")

    # ── Step 3: Symmetry Module ────────────────────────────────
    logger.info("[3/10] Applying symmetry...")
    symmetry_filled = apply_symmetry(image_array, damage_mask)
    logger.info("  ✓ Symmetry applied")

    # ── Step 4: Style Classification ───────────────────────────
    logger.info("[4/10] Classifying architectural style...")
    style = classify_style(image_array)
    logger.info(f"  ✓ Style: {style}")

    # ── Step 5: Prompt Engineering ─────────────────────────────
    logger.info("[5/10] Generating prompt...")
    prompt, negative_prompt = generate_prompt(style)
    logger.info("  ✓ Prompt generated")

    # ── Step 6: ControlNet Conditioning ────────────────────────
    logger.info("[6/10] Generating control image...")
    control_image = get_control_image(symmetry_filled)
    logger.info("  ✓ Control image ready")

    # ── Step 7: Stable Diffusion Inpainting ────────────────────
    logger.info("[7/10] Running inpainting...")
    symmetry_pil = Image.fromarray(symmetry_filled)
    restored_pil = inpaint(
        symmetry_pil, damage_mask, prompt, negative_prompt, control_image
    )
    logger.info("  ✓ Inpainting complete")

    # ── Step 8: Post-processing ────────────────────────────────
    logger.info("[8/10] Post-processing...")
    restored_array = np.array(restored_pil)
    final_image = postprocess(image_array, restored_array, damage_mask)
    logger.info("  ✓ Post-processing complete")

    # ── Step 9: Confidence Score ───────────────────────────────
    logger.info("[9/10] Computing confidence...")
    final_array = np.array(final_image)
    confidence = compute_confidence(image_array, final_array)
    logger.info(f"  ✓ Confidence: {confidence}")

    # ── Step 10: Upload Results ────────────────────────────────
    logger.info("[10/10] Uploading results...")
    mask_pil = Image.fromarray(damage_mask).convert("L")
    mask_url = upload_mask(mask_pil, job_id)
    restored_url = upload_restored(final_image, job_id)
    logger.info("  ✓ Results uploaded")

    return RestoreResponse(
        mask_url=mask_url,
        restored_url=restored_url,
        style=style,
        confidence=confidence,
    )
