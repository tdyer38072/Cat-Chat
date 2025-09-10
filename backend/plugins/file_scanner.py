# === file_scanner.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import os

def run(payload):
    folder = payload.get("folder", ".")
    keyword = payload.get("keyword", None)
    result = {}
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".py"):
                path = os.path.join(root, f)
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        content = file.read()
                        if keyword is None or keyword in content:
                            result[path] = content[:500]  # Preview only
                except Exception as e:
                    result[path] = f"Error reading file: {e}"
    return result