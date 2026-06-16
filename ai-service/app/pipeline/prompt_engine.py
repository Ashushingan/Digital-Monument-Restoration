from app.utils.logger import get_logger

logger = get_logger(__name__)

# Prompt templates per architectural style
STYLE_PROMPTS = {
    "Dravidian": "restore ancient Indian Dravidian temple, intricate stone carvings, gopuram tower, detailed sculptures, realistic texture, high detail, photographic quality, 8k",
    "Nagara": "restore ancient Indian Nagara temple, shikhara tower, ornate stone carvings, beehive-shaped spire, detailed sculptures, realistic, high detail, 8k",
    "Vesara": "restore ancient Indian Vesara temple, hybrid architectural style, stepped pyramid, detailed carvings, realistic stone texture, high detail, 8k",
    "Gothic": "restore Gothic cathedral, pointed arches, ribbed vaults, flying buttresses, stained glass, ornate stone masonry, realistic, high detail, 8k",
    "Romanesque": "restore Romanesque church, rounded arches, thick walls, sturdy pillars, stone masonry, barrel vaults, realistic, high detail, 8k",
    "Islamic": "restore Islamic monument, geometric patterns, arabesques, calligraphy, domes, minarets, intricate tilework, realistic, high detail, 8k",
    "Buddhist": "restore ancient Buddhist temple, stupa, prayer wheels, carved stone, serene architecture, lotus motifs, realistic, high detail, 8k",
    "Greek Classical": "restore ancient Greek temple, Doric columns, pediment, marble texture, classical proportions, entablature, realistic, high detail, 8k",
    "Baroque": "restore Baroque monument, ornate decorations, dramatic forms, curved surfaces, elaborate sculptures, gilded details, realistic, high detail, 8k",
    "Mughal": "restore Mughal architecture, marble inlay, pietra dura, pointed arches, onion domes, geometric gardens, realistic, high detail, 8k",
    "Khmer": "restore ancient Khmer temple, Angkor style, intricate bas-reliefs, stone towers, face carvings, jungle temple, realistic, high detail, 8k",
    "Egyptian": "restore ancient Egyptian monument, hieroglyphics, massive columns, sandstone, pylons, obelisk, realistic, high detail, 8k",
}

NEGATIVE_PROMPT = (
    "blurry, low quality, distorted, deformed, cartoon, anime, "
    "painting, sketch, watermark, text, logo, modern buildings, "
    "people, vehicles, unrealistic colors, oversaturated"
)


def generate_prompt(style: str) -> tuple[str, str]:
    """
    Step 6: Generate restoration prompt based on architectural style.
    
    Args:
        style: Detected architectural style
    
    Returns:
        Tuple of (positive_prompt, negative_prompt)
    """
    prompt = STYLE_PROMPTS.get(
        style,
        f"restore ancient monument in {style} architecture, high detail, realistic, photographic quality, 8k"
    )
    logger.info(f"Generated prompt for style '{style}': {prompt[:80]}...")
    return prompt, NEGATIVE_PROMPT
