# === whisper_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import os
import base64
import json
from datetime import datetime

DRIVE_SYNC_ENABLED = os.getenv("DRIVE_SYNC_ENABLED", "true").lower() == "true"
TRACE_FOLDER = "evolution_snapshots"
MEMORY_PATH = os.path.join(os.path.dirname(__file__), "memory.json")
FOLDER_MAP_PATH = os.path.join(os.path.dirname(__file__), "folder_map.json")

def run(payload):
    # Redirected to plugin-style run
    try:
        return send_voice_file(payload)
    except Exception as e:
        return {'error': str(e)}
    if tags is None:
        tags = ["voice", "whisper"]

    try:
        with open(file_path, "rb") as f:
            audio_bytes = f.read()
            encoded = base64.b64encode(audio_bytes).decode("utf-8")

        transcript = "[voice] " + file_path  # Placeholder, real transcript should come from actual Whisper

        # Inject to memory
        memory_data = {}
        if os.path.exists(MEMORY_PATH):
            with open(MEMORY_PATH, "r", encoding="utf-8") as f:
                memory_data = json.load(f)
        traces = memory_data.get("whisper_traces", [])
        traces.insert(0, {"timestamp": datetime.utcnow().isoformat(), "transcript": transcript})
        memory_data["whisper_traces"] = traces[:10]
        with open(MEMORY_PATH, "w", encoding="utf-8") as f:
            json.dump(memory_data, f, indent=2)

        # Optionally upload to Drive
        if DRIVE_SYNC_ENABLED:
            try:
                with open(FOLDER_MAP_PATH, "r", encoding="utf-8") as fm:
                    folder_map = json.load(fm)
                folder_id = folder_map.get(TRACE_FOLDER)
                if folder_id:
                    from drive_sync import upload_file_to_backend
                    filename = f"trace_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
                    blob = {
                        "transcript": transcript,
                        "source": file_path,
                        "tags": tags,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    with open(filename, "w", encoding="utf-8") as f:
                        json.dump(blob, f, indent=2)
                    upload_file_to_backend(filename)
                    os.remove(filename)
            except Exception as e:
                print("⚠️ Drive upload failed:", e)

        return {"status": "✅ trace handled", "transcript": transcript}

    except Exception as e:
        return {"error": str(e)}