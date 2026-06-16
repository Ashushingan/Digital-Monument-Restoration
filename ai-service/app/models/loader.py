import torch
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Singleton model cache
_models = {}


def get_device():
    """Get the computation device (CPU or CUDA)."""
    settings = get_settings()
    if settings.device == "cuda" and torch.cuda.is_available():
        device = torch.device("cuda")
        logger.info(f"Using CUDA device: {torch.cuda.get_device_name(0)}")
        logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_mem / 1e9:.1f} GB")
    else:
        device = torch.device("cpu")
        logger.info("Using CPU device")
    return device


def load_clip_model():
    """Load CLIP model for style classification."""
    if "clip_model" in _models and "clip_processor" in _models:
        return _models["clip_model"], _models["clip_processor"]

    from transformers import CLIPModel, CLIPProcessor

    settings = get_settings()
    logger.info(f"Loading CLIP model: {settings.clip_model}")

    processor = CLIPProcessor.from_pretrained(
        settings.clip_model,
        cache_dir=settings.model_cache_dir,
    )
    model = CLIPModel.from_pretrained(
        settings.clip_model,
        cache_dir=settings.model_cache_dir,
    )
    model.eval()

    device = get_device()
    # CLIP is lightweight enough for CPU
    model = model.to(device)

    _models["clip_model"] = model
    _models["clip_processor"] = processor
    logger.info("CLIP model loaded successfully")
    return model, processor


def load_segmentation_model():
    """
    Load segmentation model for damage detection.
    Uses a lightweight approach combining edge detection with
    a pretrained segmentation model.
    """
    if "seg_model" in _models and "seg_processor" in _models:
        return _models["seg_model"], _models["seg_processor"]

    from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

    settings = get_settings()
    model_name = "nvidia/segformer-b0-finetuned-ade-512-512"
    logger.info(f"Loading segmentation model: {model_name}")

    processor = SegformerImageProcessor.from_pretrained(
        model_name,
        cache_dir=settings.model_cache_dir,
    )
    model = SegformerForSemanticSegmentation.from_pretrained(
        model_name,
        cache_dir=settings.model_cache_dir,
    )
    model.eval()

    _models["seg_model"] = model
    _models["seg_processor"] = processor
    logger.info("Segmentation model loaded successfully")
    return model, processor


def load_inpainting_pipeline():
    """Load Stable Diffusion inpainting pipeline with ControlNet."""
    if "inpaint_pipeline" in _models:
        return _models["inpaint_pipeline"]

    from diffusers import (
        StableDiffusionInpaintPipeline,
        ControlNetModel,
        StableDiffusionControlNetInpaintPipeline,
    )

    settings = get_settings()
    device = get_device()

    logger.info(f"Loading ControlNet model: {settings.controlnet_model}")
    controlnet = ControlNetModel.from_pretrained(
        settings.controlnet_model,
        torch_dtype=torch.float32,  # CPU requires float32
        cache_dir=settings.model_cache_dir,
    )

    logger.info(f"Loading SD Inpainting pipeline: {settings.sd_model}")
    pipe = StableDiffusionControlNetInpaintPipeline.from_pretrained(
        settings.sd_model,
        controlnet=controlnet,
        torch_dtype=torch.float32,
        cache_dir=settings.model_cache_dir,
        safety_checker=None,  # Disable for architectural content
    )

    # CPU optimizations
    if device.type == "cpu":
        pipe.enable_attention_slicing(1)
        logger.info("Enabled attention slicing for CPU inference")
    else:
        pipe = pipe.to(device)
        try:
            pipe.enable_xformers_memory_efficient_attention()
            logger.info("Enabled xformers memory efficient attention")
        except Exception:
            pipe.enable_attention_slicing(1)
            logger.info("xformers not available, using attention slicing")

    _models["inpaint_pipeline"] = pipe
    logger.info("Inpainting pipeline loaded successfully")
    return pipe


def preload_models():
    """Preload all models at startup for faster first inference."""
    logger.info("Preloading models...")
    try:
        load_clip_model()
        logger.info("[OK] CLIP loaded")
    except Exception as e:
        logger.error(f"Failed to preload CLIP: {e}")

    try:
        load_segmentation_model()
        logger.info("[OK] Segmentation model loaded")
    except Exception as e:
        logger.error(f"Failed to preload segmentation model: {e}")

    try:
        load_inpainting_pipeline()
        logger.info("[OK] Inpainting pipeline loaded")
    except Exception as e:
        logger.error(f"Failed to preload inpainting pipeline: {e}")

    logger.info("Model preloading complete")


def unload_models():
    """Unload all models to free memory."""
    global _models
    _models.clear()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    logger.info("All models unloaded")
