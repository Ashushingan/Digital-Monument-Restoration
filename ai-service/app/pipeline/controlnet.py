import numpy as np
import cv2
from PIL import Image
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_control_image(image_array: np.ndarray) -> Image.Image:
    """
    Step 7: Generate ControlNet conditioning image using Canny edge detection.
    
    Args:
        image_array: Input image (H, W, 3), uint8
    
    Returns:
        Canny edge map as PIL Image
    """
    logger.info("Generating ControlNet conditioning image (Canny edges)...")

    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)

    # Apply bilateral filter to reduce noise while preserving edges
    filtered = cv2.bilateralFilter(gray, 9, 75, 75)

    # Multi-scale Canny for better structural capture
    edges_fine = cv2.Canny(filtered, 50, 150)
    edges_coarse = cv2.Canny(filtered, 30, 100)

    # Combine edges
    edges = cv2.bitwise_or(edges_fine, edges_coarse)

    # Dilate slightly to strengthen structural lines
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    edges = cv2.dilate(edges, kernel, iterations=1)

    # Convert to 3-channel for ControlNet
    edges_rgb = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
    control_image = Image.fromarray(edges_rgb)

    logger.info(f"Control image generated: {control_image.size}")
    return control_image
