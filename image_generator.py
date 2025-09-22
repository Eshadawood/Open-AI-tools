import base64
import requests
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

prompt = """
Draw a gorgeous image of a lounge made of white owl feathers, snaking its way through a serene winter landscape.

"""

response = client.images.generate(
    model="dall-e-3",
    prompt=prompt,
    size="1024x1024"
)

# Get the image URL
image_url = response.data[0].url
print("🖼️ Image URL:", image_url)

# Download the image
res = requests.get(image_url)

if res.status_code == 200:
    with open("river.png", "wb") as f:
        f.write(res.content)
    print("✅ river.png saved at:", os.path.abspath("bath-set-result.png"))
else:
    print("❌ Failed to download image. Status code:", res.status_code)
