import numpy as np
import cv2
from PIL import Image
from app.utils.logger import get_logger

logger = get_logger(__name__)


def postprocess(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray,
) -> Image.Image:
    """
    Step 9: Post-processing - blend edges and remove artifacts.
    
    Args:
        original: Original image array (H, W, 3)
        restored: Restored image array (H, W, 3)
        mask: Binary damage mask (H, W)
    
    Returns:
        Final blended PIL Image
    """
    logger.info("Post-processing: blending and artifact removal...")

    # Ensure same size
    if original.shape != restored.shape:
        restored_img = Image.fromarray(restored)
        restored_img = restored_img.resize(
            (original.shape[1], original.shape[0]), Image.LANCZOS
        )
        restored = np.array(restored_img)

    h, w = original.shape[:2]

    # ── Step 1: Create smooth blending mask ────────────────────
    # Gaussian blur the mask edges for smooth transition
    mask_float = mask.astype(np.float32) / 255.0
    blur_size = max(21, min(h, w) // 10) | 1  # Ensure odd
    blended_mask = cv2.GaussianBlur(mask_float, (blur_size, blur_size), 0)
    blended_mask = np.clip(blended_mask, 0, 1)

    # Expand to 3 channels
    blended_mask_3ch = np.stack([blended_mask] * 3, axis=-1)

    # ── Step 2: Alpha composite ────────────────────────────────
    result = (
        original.astype(np.float32) * (1 - blended_mask_3ch) +
        restored.astype(np.float32) * blended_mask_3ch
    ).astype(np.uint8)

    # ── Step 3: Remove artifacts with bilateral filter ─────────
    # Apply only to restored regions
    filtered = cv2.bilateralFilter(result, 9, 75, 75)

    # Blend filtered with result using mask
    inner_mask = cv2.erode(mask, np.ones((5, 5), np.uint8), iterations=2)
    inner_float = inner_mask.astype(np.float32) / 255.0
    inner_3ch = np.stack([inner_float] * 3, axis=-1)

    result = (
        result.astype(np.float32) * (1 - inner_3ch * 0.3) +
        filtered.astype(np.float32) * (inner_3ch * 0.3)
    ).astype(np.uint8)

    # ── Step 4: Color harmonization ────────────────────────────
    # Match histogram of restored region to original's intact region
    result = _harmonize_colors(original, result, mask)

    logger.info("Post-processing complete")
    return Image.fromarray(result)


def _harmonize_colors(original, result, mask):
    """Match color distribution of restored region to original."""
    try:
        intact_mask = (mask == 0)
        if np.sum(intact_mask) < 100:
            return result

        lab_original = cv2.cvtColor(original, cv2.COLOR_RGB2LAB).astype(np.float32)
        lab_result = cv2.cvtColor(result, cv2.COLOR_RGB2LAB).astype(np.float32)

        for ch in range(3):
            orig_intact = lab_original[:, :, ch][intact_mask]
            res_restored = lab_result[:, :, ch][mask > 0]

            if len(orig_intact) == 0 or len(res_restored) == 0:
                continue

            orig_mean, orig_std = np.mean(orig_intact), np.std(orig_intact) + 1e-6
            res_mean, res_std = np.mean(res_restored), np.std(res_restored) + 1e-6

            # Normalize restored region to match intact region stats
            lab_result[:, :, ch][mask > 0] = (
                (lab_result[:, :, ch][mask > 0] - res_mean) *
                (orig_std / res_std) + orig_mean
            )

        lab_result = np.clip(lab_result, 0, 255).astype(np.uint8)
        result = cv2.cvtColor(lab_result, cv2.COLOR_LAB2RGB)
        return result
    except Exception as e:
        logger.warning(f"Color harmonization failed: {e}")
        return result
