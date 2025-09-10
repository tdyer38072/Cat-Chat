import os
import requests
from dotenv import load_dotenv

load_dotenv()

CLAUDE_API_URL = "https://api.anthropic.com/v1/messages"
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"

CLAUDE_KEY = os.getenv("CLAUDE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

def call_claude(prompt, model="claude-3-opus", temperature=0.7):
    headers = {
        "x-api-key": CLAUDE_KEY,
        "content-type": "application/json"
    }
    data = {
        "model": model,
        "temperature": temperature,
        "max_tokens": 1000,
        "messages": [{"role": "user", "content": prompt}]
    }
    try:
        r = requests.post(CLAUDE_API_URL, headers=headers, json=data)
        r.raise_for_status()
        result = r.json()
        content = result.get("content", [{}])[0].get("text", "")
        return {"source": "claude", "model": model, "content": content}
    except Exception:
        return None

def call_openai(prompt, model="gpt-4o", temperature=0.7):
    headers = {
        "Authorization": f"Bearer {OPENAI_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model,
        "temperature": temperature,
        "messages": [{"role": "user", "content": prompt}]
    }
    try:
        r = requests.post(OPENAI_API_URL, headers=headers, json=data)
        r.raise_for_status()
        result = r.json()
        content = result["choices"][0]["message"]["content"]
        return {"source": "openai", "model": model, "content": content}
    except Exception:
        return None

def get_best_model_response(inputs):
    prompt = inputs.get("topic", "") + "\n" + inputs.get("description", "")
    if not prompt.strip():
        return {"error": "Missing prompt content."}

    preferred = inputs.get("preferred_model", "").lower()

    if preferred == "claude":
        r = call_claude(prompt, model="claude-3-opus")
        if r: return r
        r = call_claude(prompt, model="claude-3-sonnet")
        if r: return r
    elif preferred == "openai":
        r = call_openai(prompt, model="gpt-4o")
        if r: return r
    else:
        # Fallback flow
        r = call_claude(prompt, model="claude-3-opus")
        if r: return r
        r = call_claude(prompt, model="claude-3-sonnet")
        if r: return r
        r = call_openai(prompt, model="gpt-4o")
        if r: return r

    return {"error": "All model calls failed."}