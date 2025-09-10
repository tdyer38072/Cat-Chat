
# model_autopilot.py

def classify_task(prompt: str) -> str:
    prompt = prompt.lower()
    if any(word in prompt for word in ["guide", "how do i", "help me", "explain"]):
        return "instruction"
    elif any(word in prompt for word in ["build", "generate", "create", "write", "construct"]):
        return "generation"
    elif any(word in prompt for word in ["summarize", "tl;dr", "condense"]):
        return "summarization"
    elif any(word in prompt for word in ["plugin", "form", "plugin form", "field names"]):
        return "plugin"
    elif any(word in prompt for word in ["dialogue", "roleplay", "character", "chat"]):
        return "persona"
    elif any(word in prompt for word in ["simple", "quick", "basic", "local", "private"]):
        return "local"
    return "general"

def model_autopilot(prompt: str, available_models: list[str]) -> str:
    task = classify_task(prompt)

    # Priority routing with local-first approach
    task_model_map = {
        "local": "catchat",        # Local CAT CHAT model (highest priority)
        "instruction": "catchat",   # Keep simple instructions local
        "generation": "claude",     # Creative content to Claude
        "summarization": "openai",  # Summarization to OpenAI 
        "plugin": "openai",        # Plugin forms to OpenAI
        "persona": "claude",       # Roleplay to Claude
        "general": "catchat"       # Default to local
    }

    preferred = task_model_map.get(task, "catchat")
    
    # Priority order: local catchat -> claude -> openai
    if preferred == "catchat" and "catchat" in available_models:
        return "catchat"
    elif preferred in available_models:
        return preferred
    elif "catchat" in available_models:
        return "catchat"  # Fallback to local if available
    elif "claude" in available_models:
        return "claude"
    elif "openai" in available_models:
        return "openai"
    
    return available_models[0] if available_models else "openai"
