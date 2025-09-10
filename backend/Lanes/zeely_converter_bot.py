from utils.llm import turbo, claude_with_personality

def run(payload):
    prompt = (payload.get("prompt") or "").strip()
    tone = payload.get("tone", "upbeat and clear")
    format_type = payload.get("format", "content")

    if not prompt:
        return {"error": "Missing prompt for Zeely-style generator."}

    formatted = f"""Act like a branding and growth assistant.
Respond in a {tone} tone.
Output format: {format_type.upper()}.
Prompt to expand: {prompt}"""

    try:
        reply = turbo(formatted)
    except Exception:
        try:
            reply = claude_with_personality(formatted)
        except Exception:
            reply = "⚠️ Failed to generate response."

    return {"response": reply}