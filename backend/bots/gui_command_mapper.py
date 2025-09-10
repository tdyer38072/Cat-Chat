
import os
import json

def run(payload):
    try:
        if not os.path.exists("gui_memory.json"):
            return {"status": "❌ gui_memory.json missing"}

        with open("gui_memory.json", "r", encoding="utf-8") as f:
            gui_data = json.load(f)

        components = gui_data.get("components", {})
        command_map = {}

        for comp in components:
            command_map[f"open_{comp.lower()}"] = {
                "description": f"Load {comp} view",
                "component": comp,
                "prompt": f"#gui: load {comp} view"
            }

        with open("gui_commands.json", "w", encoding="utf-8") as out:
            json.dump(command_map, out, indent=2)

        return {
            "status": "✅ GUI commands mapped",
            "commands_built": len(command_map)
        }

    except Exception as e:
        return {"status": "❌ GUI mapping failed", "error": str(e)}
