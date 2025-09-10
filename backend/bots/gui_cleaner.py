
import os
import json

def run(payload):
    try:
        if os.path.exists("gui_memory.json"):
            os.remove("gui_memory.json")
        if os.path.exists("gui_cache.json"):
            os.remove("gui_cache.json")
        return {"status": "✅ GUI memory wiped"}
    except Exception as e:
        return {"status": "❌ Wipe failed", "error": str(e)}
