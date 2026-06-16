import google.generativeai as genai
import os
from PIL import Image

genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

def test():
    model = genai.GenerativeModel("gemini-2.5-flash")
    img = Image.new('RGB', (512, 512), color = 'white')
    prompt = "Hello, reply with OK"
    try:
        response = model.generate_content([img, prompt])
        print("Response:", response.text)
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test()
