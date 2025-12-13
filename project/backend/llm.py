# backend/llm.py
import requests
import os

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")


def generate(prompt: str, model: str = "llama3.1:8b"):
    """
    Basic generate endpoint (single prompt).
    """
    url = f"{OLLAMA_URL}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    resp = requests.post(url, json=payload, timeout=200)
    resp.raise_for_status()

    data = resp.json()
    return data.get("response", "").strip()


def chat_messages(messages, model: str = "llama3.1:8b"):
    """
    Chat endpoint with messages list = [{"role": "...", "content": "..."}]
    """
    url = f"{OLLAMA_URL}/api/chat"
    payload = {
        "model": model,
        "messages": messages,
        "stream": False
    }
    resp = requests.post(url, json=payload, timeout=200)
    resp.raise_for_status()

    data = resp.json()
    if "message" in data:
        return data["message"].get("content", "").strip()

    if "response" in data:
        return data["response"]

    # fallback
    return str(data)
