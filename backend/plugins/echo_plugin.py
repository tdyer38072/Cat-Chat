# === echo_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

def run(payload):
    text = payload.get("text", "")
    return {"echo": text}