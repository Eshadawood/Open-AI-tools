import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API key from .env
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

# Create OpenAI client
client = OpenAI(api_key=api_key)

def chat():
    print("🤖 OpenAI Chatbot — type 'quit' to exit.")
    conversation = []

    while True:
        user_input = input("You: ")
        if user_input.lower() == "quit":
            break

        conversation.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="gpt-4o-mini",  # or "gpt-4o-mini"
            messages=conversation
        )

        bot_reply = response.choices[0].message.content
        print("Bot:", bot_reply)

        conversation.append({"role": "assistant", "content": bot_reply})

if __name__ == "__main__":
    chat()
