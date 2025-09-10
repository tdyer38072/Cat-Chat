# === startup_check.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import os
import hashlib

CORE_FILES = ["app.py", "memory.json", "command_registry.json", "bot_registry.json"]
EXPECTED_HASHES = {
    "app.py": "SHA256:placeholder",
    "memory.json": "SHA256:placeholder",
    "command_registry.json": "SHA256:placeholder",
    "bot_registry.json": "SHA256:placeholder"
}

def sha256sum(filepath):
    try:
        with open(filepath, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except:
        return None

def run_startup_check():
    issues = []
    for f in CORE_FILES:
        current = sha256sum(f)
        expected = EXPECTED_HASHES.get(f, "").split(":")[-1]
        if expected and current != expected:
            issues.append(f)
    return issues