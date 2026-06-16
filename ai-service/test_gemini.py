import google.generativeai as genai
import sys
import os
from PIL import Image

genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

def test():
    model = genai.GenerativeModel("gemini-1.5-flash")
    img = Image.new('RGB', (512, 512), color = 'white') # Dummy image
    prompt = """You are an expert image analysis AI helping with object restoration.
The image shows a chair with the following damage: broken leg
Your task:
1. Identify the EXACT region that is damaged or missing.
2. Return the bounding box of that region as normalised coordinates (0.0 to 1.0),
   where (0,0) is top-left and (1,1) is bottom-right.
3. Write a precise Stable Diffusion inpainting prompt (for the MASKED region only)
   that describes what a PERFECT, UNDAMAGED version of that part should look like.
   The prompt must be photorealistic, highly detailed, match the object's existing
   style/material/color, and must NOT describe damage.

Respond with ONLY valid JSON in this exact format:
{
  "bbox": {"x1": 0.0, "y1": 0.0, "x2": 1.0, "y2": 1.0},
  "prompt": "your restoration prompt here"
}"""
    response = model.generate_content([img, prompt])
    print(response.text)

if __name__ == "__main__":
    test()
