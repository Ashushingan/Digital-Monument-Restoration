import httpx
import numpy as np
from PIL import Image
from io import BytesIO
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def preprocess(image_url: str) -> tuple[Image.Image, np.ndarray]:
    """
    Step 1-2: Load image from URL and preprocess.

    - Downloads image from URL
    - Resizes to 512x512
    - Normalizes pixel values
    - Returns both PIL Image and numpy array

    Args:
        image_url: URL of the image (Cloudinary URL)

    Returns:
        Tuple of (PIL.Image in RGB, np.ndarray normalized 0-255)
    """
    settings = get_settings()
    target_size = (settings.image_size, settings.image_size)

    logger.info(f"Downloading image from: {image_url[:80]}...")

    # Download the image
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(image_url)
        response.raise_for_status()

    # Load as PIL Image
    image = Image.open(BytesIO(response.content))

    # Convert to RGB (handle RGBA, grayscale, etc.)
    if image.mode != "RGB":
        image = image.convert("RGB")
        logger.info(f"Converted image mode to RGB")

    # Store original size for reference
    original_size = image.size
    logger.info(f"Original image size: {original_size}")

    # Resize to target size (512x512)
    image = image.resize(target_size, Image.LANCZOS)
    logger.info(f"Resized to: {target_size}")

    # Convert to numpy array (0-255 uint8)
    image_array = np.array(image, dtype=np.uint8)

    # Verify shape
    assert image_array.shape == (settings.image_size, settings.image_size, 3), \
        f"Expected shape ({settings.image_size}, {settings.image_size}, 3), got {image_array.shape}"

    logger.info(f"Preprocessed image: shape={image_array.shape}, dtype={image_array.dtype}")
    return image, image_array
