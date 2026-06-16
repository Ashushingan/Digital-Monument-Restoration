import cloudinary
import cloudinary.uploader
from PIL import Image
from io import BytesIO
import base64
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


def init_cloudinary():
    """Initialize Cloudinary with credentials."""
    settings = get_settings()
    cloudinary.config(
        cloud_name=settings.cloudinary_cloud_name,
        api_key=settings.cloudinary_api_key,
        api_secret=settings.cloudinary_api_secret,
    )
    logger.info("Cloudinary initialized")


def upload_image(image: Image.Image, folder: str, public_id: str) -> str:
    """
    Upload a PIL Image to Cloudinary.
    
    Args:
        image: PIL Image to upload
        folder: Cloudinary folder path
        public_id: Public ID for the image
    
    Returns:
        Secure URL of the uploaded image
    """
    # Convert PIL Image to bytes
    buffer = BytesIO()
    image.save(buffer, format="PNG", quality=95)
    buffer.seek(0)

    logger.info(f"Uploading image to Cloudinary: {folder}/{public_id}")

    result = cloudinary.uploader.upload(
        buffer,
        folder=folder,
        public_id=public_id,
        resource_type="image",
        format="png",
        overwrite=True,
    )

    url = result["secure_url"]
    logger.info(f"Upload complete: {url[:80]}...")
    return url


def upload_mask(mask_image: Image.Image, job_id: str) -> str:
    """Upload damage mask to Cloudinary."""
    return upload_image(
        mask_image,
        folder="monument-restoration/masks",
        public_id=f"mask_{job_id}",
    )


def upload_restored(restored_image: Image.Image, job_id: str) -> str:
    """Upload restored image to Cloudinary."""
    return upload_image(
        restored_image,
        folder="monument-restoration/restored",
        public_id=f"restored_{job_id}",
    )
