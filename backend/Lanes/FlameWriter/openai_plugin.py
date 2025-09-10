
import os
import openai

def run(payload):
    api_key = os.getenv("OPENAI_API_KEY") or payload.get("api_key")
    if not api_key:
        return {"error": "Missing OpenAI API key"}

    prompt = payload.get("prompt", "")
    model = payload.get("model", "gpt-4o")
    temperature = payload.get("temperature", 0.7)
    max_tokens = payload.get("max_tokens", 1000)

    if not prompt:
        return {"error": "Missing prompt input."}

    openai.api_key = api_key

    try:
        response = openai.ChatCompletion.create(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )
        text = response["choices"][0]["message"]["content"]
        return {
            "model": model,
            "text": text,
            "tokens_used": response["usage"]["total_tokens"]
        }
    except Exception as e:
        return {"error": str(e)}
