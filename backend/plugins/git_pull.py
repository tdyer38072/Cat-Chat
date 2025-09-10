# === git_pull.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import subprocess

def run(payload):
    folder = payload.get("repo_path", ".")
    try:
        result = subprocess.run(
            ["git", "-C", folder, "pull"],
            capture_output=True,
            text=True
        )
        return {"status": "✅ pulled", "output": result.stdout, "errors": result.stderr}
    except Exception as e:
        return {"error": str(e)}