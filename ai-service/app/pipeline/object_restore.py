"""
Object Restoration Pipeline
============================
Demo mode pipeline branch that handles general objects (chairs, animals,
humans, flowers, vases, etc.) with missing or damaged parts.

Instead of the monument-specific CV heuristics, this branch:
1. Uses Gemini Vision to understand the damage and localize it as a
   bounding-box mask.
2. Generates an object-aware, highly-specific SD inpainting prompt.
3. Feeds both into the existing SD inpainting step.
"""

import re
import json
import base64
import numpy as np
import cv2
from io import BytesIO
from PIL import Image
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ──────────────────────────────────────────────────────────────
# Gemini Vision  →  damage bounding box + restoration prompt
# ──────────────────────────────────────────────────────────────

def analyze_object_damage(
    pil_image: Image.Image,
    object_type: str,
    damage_hint: str,
) -> tuple[dict, str]:
    """
    Ask Gemini Vision to:
    1. Locate the damaged region as normalised bounding box (0-1 coords)
    2. Generate a positive SD inpainting prompt for the restored object

    Returns:
        (bbox_dict, positive_prompt)
        bbox_dict = {"x1": float, "y1": float, "x2": float, "y2": float}
                    all values in range [0, 1]
    """
    settings = get_settings()

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.google_api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
    except Exception as e:
        logger.error(f"Gemini init failed: {e}")
        return _fallback_bbox(), _fallback_prompt(object_type, damage_hint)

    # Encode image to base64
    buf = BytesIO()
    pil_image.save(buf, format="JPEG", quality=85)
    img_b64 = base64.b64encode(buf.getvalue()).decode()

    prompt = f"""You are an expert image analysis AI helping with object restoration.

The image shows a {object_type} with the following damage: {damage_hint}

Your task:
1. Identify the EXACT region that is damaged or missing.
2. Return the bounding box of that region as normalised coordinates (0.0 to 1.0),
   where (0,0) is top-left and (1,1) is bottom-right.
3. Write a precise Stable Diffusion inpainting prompt (for the MASKED region only)
   that describes what a PERFECT, UNDAMAGED version of that part should look like.
   The prompt must be photorealistic, highly detailed, match the object's existing
   style/material/color, and must NOT describe damage.

Respond with ONLY valid JSON in this exact format:
{{
  "bbox": {{"x1": 0.0, "y1": 0.0, "x2": 1.0, "y2": 1.0}},
  "prompt": "your restoration prompt here"
}}

Rules for the prompt:
- Be very specific about the object part being restored
- Match material (wood, metal, ceramic, fur, skin, petals, etc.)
- Include lighting and texture cues
- End with: photorealistic, 8k, high detail, seamless, studio lighting
- Do NOT use words like "restore", "fix", "repair", "damage", "missing"
"""

    try:
        response = model.generate_content([
            {"mime_type": "image/jpeg", "data": img_b64},
            prompt,
        ])
        raw = response.text.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        data = json.loads(raw)

        bbox = data["bbox"]
        # Clamp to [0,1]
        bbox = {k: max(0.0, min(1.0, float(v))) for k, v in bbox.items()}
        pos_prompt = str(data["prompt"])

        logger.info(f"Gemini bbox: {bbox}")
        logger.info(f"Gemini prompt: {pos_prompt[:100]}...")
        return bbox, pos_prompt

    except Exception as e:
        logger.error(f"Gemini analysis failed: {e}. Using fallback.")
        return _fallback_bbox(), _fallback_prompt(object_type, damage_hint)


def _fallback_bbox() -> dict:
    """Centre 40% of image as fallback damage region."""
    return {"x1": 0.3, "y1": 0.3, "x2": 0.7, "y2": 0.7}


def _fallback_prompt(object_type: str, damage_hint: str) -> str:
    return (
        f"a perfect, undamaged {object_type}, seamlessly restored, "
        f"photorealistic, 8k, high detail, studio lighting, no blemishes"
    )


# ──────────────────────────────────────────────────────────────
# Bbox  →  inpainting mask
# ──────────────────────────────────────────────────────────────

def bbox_to_mask(
    bbox: dict,
    image_size: int,
    expand_px: int = 20,
) -> np.ndarray:
    """
    Convert a normalised bounding box to a binary uint8 mask.

    Args:
        bbox:        {"x1", "y1", "x2", "y2"} in [0,1]
        image_size:  square image side length in pixels
        expand_px:   pixels to expand bbox so SD has context at edges

    Returns:
        np.ndarray of shape (image_size, image_size), dtype uint8, values 0|255
    """
    mask = np.zeros((image_size, image_size), dtype=np.uint8)

    x1 = max(0, int(bbox["x1"] * image_size) - expand_px)
    y1 = max(0, int(bbox["y1"] * image_size) - expand_px)
    x2 = min(image_size, int(bbox["x2"] * image_size) + expand_px)
    y2 = min(image_size, int(bbox["y2"] * image_size) + expand_px)

    mask[y1:y2, x1:x2] = 255

    # Soft-feather the edges with a slight blur so SD blends cleanly
    mask = cv2.GaussianBlur(mask, (15, 15), 0)
    _, mask = cv2.threshold(mask, 10, 255, cv2.THRESH_BINARY)

    logger.info(
        f"Object mask: bbox=[{x1},{y1},{x2},{y2}] "
        f"({np.sum(mask>0)/mask.size*100:.1f}% of image)"
    )
    return mask.astype(np.uint8)


# ──────────────────────────────────────────────────────────────
# Negative prompt  (object-specific, no monument terms)
# ──────────────────────────────────────────────────────────────

OBJECT_NEGATIVE_PROMPT = (
    "blurry, low quality, distorted, deformed, cartoon, anime, "
    "sketch, painting, watermark, text, logo, extra limbs, "
    "extra legs, extra arms, mutation, bad anatomy, unrealistic colors, "
    "oversaturated, noisy, grain, artifacts, duplicate, horror"
)


def get_object_negative_prompt() -> str:
    return OBJECT_NEGATIVE_PROMPT
