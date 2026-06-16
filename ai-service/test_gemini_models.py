import google.generativeai as genai
import sys
import os

genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

def test():
    models = genai.list_models()
    for m in models:
        if "generateContent" in m.supported_generation_methods:
            print(m.name)

if __name__ == "__main__":
    test()
