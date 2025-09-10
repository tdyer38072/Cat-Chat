
import json

def run(payload):
    try:
        data = payload or {}
        command = data.get("command", "").strip()
        if not command:
            return {"error": "Missing 'command' in payload"}
        with open("agent_trigger.json", "w", encoding="utf-8") as f:
            json.dump({ "command": command }, f)
        return {"status": f"✅ Trigger set for {command}"}
    except Exception as e:
        return {"error": str(e)}
