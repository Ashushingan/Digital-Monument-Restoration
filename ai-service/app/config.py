import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    # Server
    ai_port: int = 8000
    device: str = "cpu"  # "cpu" or "cuda"
    debug: bool = False

    # Google Gemini
    google_api_key: str = ""

    # Cloudinary
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    # Model paths (HuggingFace model IDs)
    model_cache_dir: str = "./model_cache"
    sd_model: str = "runwayml/stable-diffusion-inpainting"
    controlnet_model: str = "lllyasviel/control_v11p_sd15_canny"
    clip_model: str = "openai/clip-vit-base-patch32"

    # Pipeline settings
    image_size: int = 512
    inference_steps: int = 20  # Reduced for CPU speed
    guidance_scale: float = 7.5
    controlnet_conditioning_scale: float = 0.5

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
