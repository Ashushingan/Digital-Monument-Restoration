import torch
import numpy as np
from PIL import Image
from app.models.loader import load_clip_model, get_device
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Architectural styles for zero-shot classification
ARCHITECTURAL_STYLES = [
    "Dravidian architecture",
    "Nagara architecture",
    "Vesara architecture",
    "Gothic architecture",
    "Romanesque architecture",
    "Islamic architecture",
    "Buddhist architecture",
    "Greek Classical architecture",
    "Baroque architecture",
    "Mughal architecture",
    "Khmer architecture",
    "Egyptian architecture",
]


def classify_style(image_array: np.ndarray) -> str:
    """
    Step 5: Architectural style classification using CLIP zero-shot.
    
    Args:
        image_array: Input image (H, W, 3), uint8
    
    Returns:
        Predicted architectural style string
    """
    logger.info("Classifying architectural style with CLIP...")
    model, processor = load_clip_model()
    device = get_device()

    pil_image = Image.fromarray(image_array)
    
    text_labels = [f"a photo of {style}" for style in ARCHITECTURAL_STYLES]
    
    inputs = processor(
        text=text_labels,
        images=pil_image,
        return_tensors="pt",
        padding=True,
    )
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits_per_image
        probs = logits.softmax(dim=1).cpu().numpy()[0]

    top_idx = np.argmax(probs)
    style = ARCHITECTURAL_STYLES[top_idx].replace(" architecture", "")
    confidence = float(probs[top_idx])

    logger.info(f"Style classification: {style} ({confidence:.2%})")
    for i, (s, p) in enumerate(sorted(zip(ARCHITECTURAL_STYLES, probs), key=lambda x: -x[1])[:3]):
        logger.info(f"  Top {i+1}: {s} ({p:.2%})")

    return style
