import torch
import numpy as np
from PIL import Image
from app.models.loader import load_inpainting_pipeline, get_device
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


def inpaint(
    image: Image.Image,
    mask: np.ndarray,
    prompt: str,
    negative_prompt: str,
    control_image: Image.Image,
) -> Image.Image:
    """
    Step 8: Stable Diffusion inpainting with ControlNet conditioning.
    
    Args:
        image: Original PIL Image (512x512)
        mask: Binary mask array (H, W), 255 = inpaint region
        prompt: Positive prompt for generation
        negative_prompt: Negative prompt
        control_image: Canny edge control image
    
    Returns:
        Restored PIL Image
    """
    settings = get_settings()
    logger.info("Starting Stable Diffusion inpainting...")
    logger.info(f"  Steps: {settings.inference_steps}")
    logger.info(f"  Guidance scale: {settings.guidance_scale}")
    logger.info(f"  ControlNet scale: {settings.controlnet_conditioning_scale}")

    pipe = load_inpainting_pipeline()

    # Prepare mask as PIL Image
    mask_pil = Image.fromarray(mask).convert("L")
    # Ensure all inputs are 512x512
    size = (settings.image_size, settings.image_size)
    image = image.resize(size, Image.LANCZOS)
    mask_pil = mask_pil.resize(size, Image.NEAREST)
    control_image = control_image.resize(size, Image.LANCZOS)

    logger.info("Running inference (this may take several minutes on CPU)...")

    with torch.no_grad():
        result = pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            image=image,
            mask_image=mask_pil,
            control_image=control_image,
            num_inference_steps=settings.inference_steps,
            guidance_scale=settings.guidance_scale,
            controlnet_conditioning_scale=settings.controlnet_conditioning_scale,
            generator=torch.Generator().manual_seed(42),
        ).images[0]

    logger.info("Inpainting complete")
    return result
