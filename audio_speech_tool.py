from openai import OpenAI
import base64
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Generate an audio response to the given prompt
response = client.chat.completions.create(
    model="gpt-4o-audio-preview",   # ✅ audio-capable model
    modalities=["text", "audio"],
    audio={"voice": "alloy", "format": "wav"},
    messages=[
        {"role": "user", "content": "Is a golden retriever a good family dog?"}
    ],
    store=True,
)

# Inspect returned data
print(response.choices[0])

# Write audio data to a file
audio_data = response.choices[0].message.audio.data
with open("dog.wav", "wb") as f:
    f.write(base64.b64decode(audio_data))
print("Audio saved to dog.wav")