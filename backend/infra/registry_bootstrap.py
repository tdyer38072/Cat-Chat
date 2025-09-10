# === registry_bootstrap.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import json
import os

REG_PATH = "bot_registry.json"

default_bots = {
    "captionzer_super": {"enabled": True, "last_triggered": None},
    "fireclip_bot": {"enabled": True, "last_triggered": None},
    "memory_cleaner": {"enabled": True, "last_triggered": None}
}

def write_if_missing():
    if not os.path.exists(REG_PATH):
        with open(REG_PATH, "w") as f:
            json.dump({"bots": default_bots}, f, indent=2)
        print("✅ Created default bot_registry.json")
    else:
        print("✅ bot_registry.json already exists")

if __name__ == "__main__":
    write_if_missing()
