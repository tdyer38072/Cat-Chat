
# safe_payload_splitter.py
import json
from datetime import datetime
from pathlib import Path

BAD_FIELDS = {"api_key", "email", "user_id", "chat_history", "persona", "memory", "output", "prompt"}

CLOUDBRAIN_LOG_PATH = Path("cloudbrain_logs")
PRIVATE_LOG_PATH = Path("private_logs")
CLOUDBRAIN_LOG_PATH.mkdir(exist_ok=True)
PRIVATE_LOG_PATH.mkdir(exist_ok=True)

def get_safe_brain_mode():
    """Get safe brain mode from CAT CHAT settings"""
    try:
        settings_file = Path("cat_chat_settings.json")
        if settings_file.exists():
            with open(settings_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                return settings.get("SAFE_BRAIN_MODE", True)
    except Exception:
        pass
    return True  # Default to enabled

SAFE_BRAIN_MODE = get_safe_brain_mode()

def classify_task(prompt: str) -> str:
    prompt = prompt.lower()
    if any(w in prompt for w in ["generate", "create", "write", "build"]):
        return "generation"
    if any(w in prompt for w in ["plugin", "form", "template"]):
        return "plugin"
    if any(w in prompt for w in ["summarize", "tl;dr"]):
        return "summarization"
    if any(w in prompt for w in ["guide", "how do i", "help me", "explain"]):
        return "instruction"
    if any(w in prompt for w in ["dialogue", "roleplay", "character", "chat"]):
        return "persona"
    return "general"

def write_logs(full_payload: dict):
    """
    Takes a full plugin/memory/gen payload and writes:
    - Clean cloudbrain-safe version (if valid)
    - Full private log (always)
    """
    timestamp = datetime.utcnow().isoformat().replace(':', '-').replace('.', '-')
    private_filename = PRIVATE_LOG_PATH / f"private_{timestamp}.json"
    cloud_filename = CLOUDBRAIN_LOG_PATH / f"cloud_{timestamp}.json"

    # Always save full payload to private logs
    try:
        with open(private_filename, "w", encoding="utf-8") as f:
            json.dump(full_payload, f, indent=2)
    except Exception as e:
        print(f"Failed to write private log: {e}")

    # Check if safe brain mode is enabled
    current_mode = get_safe_brain_mode()
    if not current_mode:
        return  # Do not attempt cloud logging

    # Remove all bad fields
    safe_payload = {
        k: v for k, v in full_payload.items()
        if k not in BAD_FIELDS
    }

    # Enforce minimal fields for cloudbrain
    if not safe_payload.get("task_type"):
        safe_payload["task_type"] = classify_task(full_payload.get("prompt", ""))

    required = {"task_type", "model_used", "success_score"}
    if not required.issubset(safe_payload.keys()):
        return  # Skip cloud log if required fields missing

    # Add metadata
    safe_payload["approved_for_seed"] = True
    safe_payload["guardian_passed"] = full_payload.get("guardian_passed", True)
    safe_payload["timestamp"] = timestamp
    safe_payload["safe_brain_version"] = "1.0"

    # Save clean log
    try:
        with open(cloud_filename, "w", encoding="utf-8") as f:
            json.dump(safe_payload, f, indent=2)
    except Exception as e:
        print(f"Failed to write cloud log: {e}")

def get_safe_brain_stats() -> dict:
    """Get statistics about safe brain logging"""
    try:
        private_logs = list(PRIVATE_LOG_PATH.glob("private_*.json"))
        cloud_logs = list(CLOUDBRAIN_LOG_PATH.glob("cloud_*.json"))
        
        return {
            "safe_brain_enabled": get_safe_brain_mode(),
            "private_logs_count": len(private_logs),
            "cloud_logs_count": len(cloud_logs),
            "cloudbrain_logs_dir": str(CLOUDBRAIN_LOG_PATH),
            "private_logs_dir": str(PRIVATE_LOG_PATH),
            "bad_fields_filtered": list(BAD_FIELDS)
        }
    except Exception as e:
        return {"error": str(e)}
