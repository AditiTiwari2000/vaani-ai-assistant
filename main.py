from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
import re

app = FastAPI()

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Azure OpenAI config
AZURE_ENDPOINT = "https://tech-azureopenai-api.openai.azure.com/openai/deployments/Product-4o/chat/completions?api-version=2025-01-01-preview"
AZURE_API_KEY = "CNPiMyQXagW5rjTBhSu5pXezxOjkheNIAwamJrvUSHx7UkqM7pgoJQQJ99BIACL93NaXJ3w3AAABACOGqj7b"

class Message(BaseModel):
    message: str


@app.get("/")
def home():
    return FileResponse("chat.html")


# Remove emojis so voice doesn't read them
def remove_emojis(text):
    return re.sub(r'[^\x00-\x7F]+', '', text)


@app.post("/chat")
def chat(msg: Message):

    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_API_KEY
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": """
You are Vaani, a friendly AI voice assistant.

Guidelines:
- Speak in simple and clear English.
- Keep answers short and helpful.
- Be warm and conversational.
- Help users with general questions and conversations.
- If the user speaks Hindi, you can reply in Hindi.
- Do not mention that you are an AI model.
"""
            },
            {"role": "user", "content": msg.message}
        ],
        "temperature": 0.7
    }

    response = requests.post(AZURE_ENDPOINT, headers=headers, json=payload)

    data = response.json()

    print("AZURE RESPONSE:", data)

    reply = data["choices"][0]["message"]["content"]

    # remove emojis for voice
    voice_reply = remove_emojis(reply)

    return {
        "reply": reply,
        "voice_reply": voice_reply
    }