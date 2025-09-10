# === restore_agent.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import os
import json
from datetime import datetime

def run(payload):
    log = []
    try:
        def log_line(msg):
            log.append(msg)
            print("[RESTORE_AGENT] " + msg)

        base_paths = ["./", "./client/src", "./api", "./server", "./bots"]
        folder_map = {}
        bot_registry = {}
        command_registry = {}

        # === SCAN FOLDERS ===
        for path in base_paths:
            for root, dirs, files in os.walk(path):
                for name in files:
                    full = os.path.join(root, name).replace('\\', '/').replace('\\', '/')
                    if name.endswith(".py") and "bot" in name.lower():
                        bot_name = name.replace(".py", "")
                        bot_registry[bot_name] = {
                            "enabled": True,
                            "last_triggered": None,
                            "path": full
                        }
                    if name.endswith(".json") or name.endswith(".md"):
                        folder = os.path.basename(os.path.dirname(full))
                        if folder not in folder_map:
                            folder_map[folder] = os.path.dirname(full)

        # === FORCE ADD SELF TO BOT REGISTRY ===
        bot_registry["restore_agent"] = {
            "enabled": True,
            "last_triggered": None,
            "path": "bots/restore_agent.py"
        }

        # === PATCH MEMORY FILES ===
        with open("folder_map.json", "w", encoding="utf-8") as f:
            json.dump(folder_map, f, indent=2)
            log_line("✅ folder_map.json rebuilt")

        with open("bot_registry.json", "w", encoding="utf-8") as f:
            json.dump(bot_registry, f, indent=2)
            log_line("✅ bot_registry.json rebuilt")

        with open("command_registry.json", "w", encoding="utf-8") as f:
            json.dump(command_registry, f, indent=2)
            log_line("✅ command_registry.json created (empty)")

        # === RELOAD MEMORY STATE ===
        memory = {
            "timestamp": datetime.utcnow().isoformat(),
            "folder_map": folder_map,
            "bots": bot_registry,
            "commands": command_registry,
            "status": "restored"
        }
        with open("memory.json", "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=2)
            log_line("✅ memory.json restored")

        return {
            "status": "✅ Agent Restore Complete",
            "log": log,
            "summary": {
                "bots_found": len(bot_registry),
                "folders_indexed": len(folder_map)
            }
        }
    except Exception as e:
        return {"status": "❌ Restore Failed", "error": str(e), "log": log}
