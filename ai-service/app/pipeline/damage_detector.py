import numpy as np
import cv2
import torch
from PIL import Image
from app.models.loader import load_segmentation_model, get_device
from app.utils.logger import get_logger

logger = get_logger(__name__)


def detect_damage(image_array: np.ndarray) -> np.ndarray:
    """
    Step 3: Damage Detection using pretrained segmentation + edge analysis.

    Uses a multi-strategy approach:
    1. Semantic segmentation to identify structural regions
    2. Edge detection to find discontinuities
    3. Texture analysis to detect weathered/damaged areas
    4. Combine into final binary damage mask

    Args:
        image_array: Input image as numpy array (H, W, 3), uint8

    Returns:
        Binary mask (H, W) where 255 = damaged, 0 = intact
    """
    height, width = image_array.shape[:2]
    logger.info(f"Running damage detection on image: {width}x{height}")

    # ── Strategy 1: Semantic Segmentation ──────────────────────
    seg_mask = _segmentation_analysis(image_array)

    # ── Strategy 2: Edge Discontinuity Detection ───────────────
    edge_mask = _edge_discontinuity_analysis(image_array)

    # ── Strategy 3: Texture/Weathering Analysis ────────────────
    texture_mask = _texture_analysis(image_array)

    # ── Combine masks ──────────────────────────────────────────
    # Weight: segmentation (0.3) + edges (0.3) + texture (0.4)
    combined = (
        0.3 * seg_mask.astype(np.float32) +
        0.3 * edge_mask.astype(np.float32) +
        0.4 * texture_mask.astype(np.float32)
    )

    # Threshold to binary
    _, binary_mask = cv2.threshold(
        combined.astype(np.uint8), 100, 255, cv2.THRESH_BINARY
    )

    # Morphological operations for clean mask
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # Ensure minimum damage region (at least 5% of image)
    damage_ratio = np.sum(binary_mask > 0) / (height * width)
    if damage_ratio < 0.05:
        logger.warning(f"Damage ratio too low ({damage_ratio:.2%}), enhancing detection")
        binary_mask = _enhance_damage_detection(image_array, binary_mask)

    # Cap maximum damage at 60% (prevent over-detection)
    damage_ratio = np.sum(binary_mask > 0) / (height * width)
    if damage_ratio > 0.6:
        logger.warning(f"Damage ratio too high ({damage_ratio:.2%}), reducing detection")
        # Erode to reduce
        erode_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        binary_mask = cv2.erode(binary_mask, erode_kernel, iterations=2)

    final_ratio = np.sum(binary_mask > 0) / (height * width)
    logger.info(f"Damage detection complete: {final_ratio:.2%} of image marked as damaged")

    return binary_mask.astype(np.uint8)


def _segmentation_analysis(image_array: np.ndarray) -> np.ndarray:
    """Use pretrained segmentation model to identify anomalous regions."""
    try:
        model, processor = load_segmentation_model()
        device = get_device()

        pil_image = Image.fromarray(image_array)
        inputs = processor(images=pil_image, return_tensors="pt")

        with torch.no_grad():
            outputs = model(**inputs)

        # Get segmentation logits
        logits = outputs.logits
        # Upscale to original image size
        upsampled = torch.nn.functional.interpolate(
            logits,
            size=image_array.shape[:2],
            mode="bilinear",
            align_corners=False,
        )
        predicted = upsampled.argmax(dim=1).squeeze().cpu().numpy()

        # Classes that indicate potential damage/gaps in monuments
        # ADE20K classes: wall=0, building=1, sky=2, floor=3, etc.
        # Missing/sky-visible regions within structure suggest damage
        sky_class = 2
        damage_mask = np.zeros_like(predicted, dtype=np.uint8)

        # Detect sky/void regions that might be within the structure
        # (indicating holes/missing parts)
        structure_mask = (predicted != sky_class).astype(np.uint8) * 255

        # Find regions where structure is interrupted
        # Use connected components on inverted structure mask
        inverted = cv2.bitwise_not(structure_mask)

        # Small gaps in structure are likely damage
        contours, _ = cv2.findContours(inverted, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            area = cv2.contourArea(cnt)
            total_area = image_array.shape[0] * image_array.shape[1]
            # Small to medium gaps are damage, very large is just sky
            if 0.01 * total_area < area < 0.4 * total_area:
                cv2.drawContours(damage_mask, [cnt], -1, 255, -1)

        return damage_mask

    except Exception as e:
        logger.error(f"Segmentation analysis failed: {e}, falling back to edge-based")
        return np.zeros(image_array.shape[:2], dtype=np.uint8)


def _edge_discontinuity_analysis(image_array: np.ndarray) -> np.ndarray:
    """Detect structural damage via edge discontinuities."""
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)

    # Multi-scale edge detection
    edges_fine = cv2.Canny(gray, 50, 150)
    edges_coarse = cv2.Canny(gray, 30, 100)

    # Areas with broken/missing edges suggest damage
    # Dilate edges to create "expected structure" zones
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    dilated_edges = cv2.dilate(edges_coarse, kernel, iterations=3)

    # Gaps in dilated edges near structural lines suggest damage
    # Look for areas with high gradient variance (rough texture = damage)
    gradient_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gradient_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    gradient_magnitude = np.sqrt(gradient_x ** 2 + gradient_y ** 2)

    # High gradient variance in local patches indicates damage
    local_var = cv2.blur(
        (gradient_magnitude ** 2).astype(np.float32), (15, 15)
    ) - cv2.blur(gradient_magnitude.astype(np.float32), (15, 15)) ** 2

    # Normalize and threshold
    local_var = cv2.normalize(local_var, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    _, damage_mask = cv2.threshold(local_var, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return damage_mask


def _texture_analysis(image_array: np.ndarray) -> np.ndarray:
    """Detect weathered/damaged areas via texture analysis."""
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)

    # Local Binary Pattern-like texture analysis
    # Compare each pixel with its neighbors
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Standard deviation in local patches (high = rough/damaged texture)
    mean = cv2.blur(blur.astype(np.float32), (21, 21))
    sq_mean = cv2.blur((blur.astype(np.float32) ** 2), (21, 21))
    local_std = np.sqrt(np.maximum(sq_mean - mean ** 2, 0))

    # Normalize
    local_std = cv2.normalize(local_std, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    # Color irregularity (damaged stone often has different color from intact)
    hsv = cv2.cvtColor(image_array, cv2.COLOR_RGB2HSV)
    saturation = hsv[:, :, 1]

    # Low saturation regions on stone often indicate damage/weathering
    _, low_sat = cv2.threshold(saturation, 30, 255, cv2.THRESH_BINARY_INV)

    # Combine texture roughness and color anomaly
    combined = cv2.addWeighted(local_std, 0.6, low_sat, 0.4, 0)
    _, mask = cv2.threshold(combined, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return mask


def _enhance_damage_detection(image_array: np.ndarray, existing_mask: np.ndarray) -> np.ndarray:
    """Enhance damage detection when initial detection is too conservative."""
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)

    # Use adaptive thresholding to find more damaged regions
    adaptive = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 31, 10
    )

    # Focus on central region (monuments are usually centered)
    h, w = gray.shape
    center_mask = np.zeros_like(gray)
    cv2.rectangle(center_mask, (w // 6, h // 6), (5 * w // 6, 5 * h // 6), 255, -1)

    enhanced = cv2.bitwise_and(adaptive, center_mask)

    # Combine with existing
    result = cv2.bitwise_or(existing_mask, enhanced)

    # Clean up
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    result = cv2.morphologyEx(result, cv2.MORPH_CLOSE, kernel, iterations=2)

    return result
