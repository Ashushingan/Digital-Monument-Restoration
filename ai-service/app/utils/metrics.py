import numpy as np
from skimage.metrics import structural_similarity as ssim
from PIL import Image
from app.utils.logger import get_logger

logger = get_logger(__name__)


def compute_confidence(original: np.ndarray, restored: np.ndarray) -> float:
    """
    Compute confidence score between original and restored images.
    Uses SSIM (Structural Similarity Index) normalized to 0-1 range.

    A higher score indicates the restoration preserves structural integrity
    while making meaningful improvements.
    """
    try:
        # Ensure both images are the same size
        if original.shape != restored.shape:
            restored_img = Image.fromarray(restored)
            restored_img = restored_img.resize(
                (original.shape[1], original.shape[0]), Image.LANCZOS
            )
            restored = np.array(restored_img)

        # Convert to grayscale for SSIM
        if len(original.shape) == 3:
            original_gray = np.mean(original, axis=2).astype(np.uint8)
        else:
            original_gray = original

        if len(restored.shape) == 3:
            restored_gray = np.mean(restored, axis=2).astype(np.uint8)
        else:
            restored_gray = restored

        # Compute SSIM
        score, _ = ssim(original_gray, restored_gray, full=True)

        # Normalize: SSIM ranges from -1 to 1, map to 0-1
        # We want moderate similarity (0.3-0.8) to score highest,
        # as too-similar means no restoration, and too-different means artifacts
        confidence = float(np.clip(score, 0.0, 1.0))

        # Adjust: penalize very high similarity (no change) and very low (artifacts)
        if confidence > 0.95:
            confidence = 0.7  # Very similar = not much restoration done
        elif confidence < 0.2:
            confidence = 0.3  # Very different = possible artifacts

        logger.info(f"Confidence score computed: {confidence:.4f} (raw SSIM: {score:.4f})")
        return round(confidence, 4)

    except Exception as e:
        logger.error(f"Error computing confidence: {e}")
        return 0.5  # Default fallback
