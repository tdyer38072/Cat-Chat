"""
Router for optional LLM enhancement.
If OPENAI_API_KEY or ANTHROPIC_API_KEY present, you can call out to enhance drafts.
Kept separate so the runner stays offline-first by default.
"""
import os

def enhance(text: str, task: str, language: str = "English") -> str:
    # Placeholder: In production, detect keys and route to your model clients.
    # Example:
    # if os.getenv("ANTHROPIC_API_KEY"): ... call Claude
    # elif os.getenv("OPENAI_API_KEY"): ... call OpenAI
    # else: return text
    return text  # no-op by default
