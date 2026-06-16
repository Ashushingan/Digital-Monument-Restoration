import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app.routers.restore import router as restore_router
from app.models.loader import preload_models, unload_models
from app.services.cloudinary_service import init_cloudinary
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("[STARTUP] AI Restoration Service starting up...")
    
    # Initialize Cloudinary
    init_cloudinary()
    
    # Preload ML models
    logger.info("Loading ML models (this may take a few minutes)...")
    preload_models()
    logger.info("[OK] All models loaded, service ready")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI service...")
    unload_models()
    logger.info("AI service shut down cleanly")


app = FastAPI(
    title="Monument Restoration AI Service",
    description="AI-driven digital restoration of damaged monuments",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(restore_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "monument-restoration-ai",
        "version": "1.0.0",
    }


@app.get("/")
async def root():
    return {
        "service": "Monument Restoration AI Service",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("AI_PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
