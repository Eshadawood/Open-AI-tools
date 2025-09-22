import json
import requests
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Aztro API URL (POST request, parameters in URL)
AZTRO_API_URL = "https://aztro.sameerkumar.website/"

# Function to get horoscope from Aztro API
def get_horoscope(sign):
    try:
        # Aztro API expects 'sign' as query param and 'day' (optional)
        params = {'sign': sign.lower(), 'day': 'today'}
        response = requests.post(AZTRO_API_URL, params=params)
        response.raise_for_status()
        data = response.json()
        horoscope = data.get("description", "No horoscope available.")
        date = data.get("current_date", "")
        return f"Horoscope for {sign.capitalize()} ({date}):\n{horoscope}"
    except Exception as e:
        return f"Could not fetch horoscope: {e}"
functions = [
    {
        "name": "get_horoscope",
        "description": "Get today's horoscope for an astrological sign.",
        "parameters": {
            "type": "object",
            "properties": {
                "sign": {
                    "type": "string",
                    "description": "The astrological sign, e.g. Taurus or Aquarius"
                }
            },
            "required": ["sign"],
        },
    }
]

messages = []
print("🌟 Live Horoscope Chatbot with Aztro API (type 'exit' to quit) 🌟")
while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    messages.append({"role": "user", "content": user_input})
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        functions=functions,
        function_call="auto",
    )
    message = response.choices[0].message
    if message.function_call:
        func_name = message.function_call.name
        func_args = json.loads(message.function_call.arguments)
        sign = func_args.get("sign")

        # Call horoscope function
        result = get_horoscope(sign)

        messages.append(message)
        messages.append({
            "role": "function",
            "name": func_name,
            "content": result,
        })
        follow_up = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
        )
        final_reply = follow_up.choices[0].message.content
        print("Bot:", final_reply)
        messages.append({"role": "assistant", "content": final_reply})
    else:
        print("Bot:", message.content)
        messages.append({"role": "assistant", "content": message.content})
