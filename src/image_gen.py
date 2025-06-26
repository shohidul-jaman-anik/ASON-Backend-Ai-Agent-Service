import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print(f"GEMINI_API_KEY: {api_key}")  # Ensure the key is loaded correctly
# Configure the model
client = genai.Client(api_key=api_key)

def generate_image_with_gemini(prompt: str) -> any:
    try:
        response = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="16:9"
            )
        )
        image = Image.open(BytesIO(response.generated_images[0].image.image_bytes)) # Gemini currently returns image as blob or text URL depending on config
        return image
    except Exception as e:
        return f"❌ Error generating image: {e}"
