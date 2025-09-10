# === project_rebuilder.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import os
import json
from datetime import datetime

def run(payload):
    log = []
    try:
        def log_step(msg):
            log.append(msg)
            print("[REBUILDER] " + msg)

        # Scan project paths
        base_paths = ["./", "./client/src", "./api", "./server", "./bots"]
        folder_map, bot_registry, command_registry = {}, {}, {}

        for path in base_paths:
            for root, dirs, files in os.walk(path):
                for file in files:
                    full = os.path.join(root, file).replace('\\', '/').replace('\\', '/')
                    if file.endswith(".py") and "bot" in file.lower():
                        bot_id = file.replace(".py", "")
                        bot_registry[bot_id] = {
                            "enabled": True,
                            "last_triggered": None,
                            "path": full
                        }
                    if file.endswith(".json") or file.endswith(".md"):
                        section = os.path.basename(os.path.dirname(full))
                        if section not in folder_map:
                            folder_map[section] = os.path.dirname(full)

        # Force add self
        bot_registry["project_rebuilder"] = {
            "enabled": True,
            "last_triggered": None,
            "path": "bots/project_rebuilder.py"
        }

        command_registry["rebuild_project"] = {
            "description": "Rebuilds memory, bots, and folder map",
            "prompt": "#agent: full rescan and sync"
        }

        # Save rebuilt files
        json.dump(folder_map, open("folder_map.json", "w", encoding="utf-8"), indent=2)
        json.dump(bot_registry, open("bot_registry.json", "w", encoding="utf-8"), indent=2)
        json.dump(command_registry, open("command_registry.json", "w", encoding="utf-8"), indent=2)
        memory = {
            "timestamp": datetime.utcnow().isoformat(),
            "folder_map": folder_map,
            "bots": bot_registry,
            "commands": command_registry,
            "status": "rebuilt"
        }
        json.dump(memory, open("memory.json", "w", encoding="utf-8"), indent=2)

        log_step("✅ folder_map.json saved")
        log_step("✅ bot_registry.json saved (includes self)")
        log_step("✅ command_registry.json saved")
        log_step("✅ memory.json updated")

        return {
            "status": "✅ CAT CHAT project rebuilt",
            "summary": {
                "folders": len(folder_map),
                "bots": len(bot_registry),
                "commands": len(command_registry)
            },
            "log": log
        }

    except Exception as e:
        return {"error": str(e), "log": log}
