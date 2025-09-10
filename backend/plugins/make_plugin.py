# === make_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import os
import requests

DEFAULT_MAKE_WEBHOOK = os.getenv("MAKE_WEBHOOK_URL")

def run(payload):
    # Redirected to plugin-style run
    try:
        return run_make_hook(payload)
    except Exception as e:
        return {'error': str(e)}
    url = webhook_override or DEFAULT_MAKE_WEBHOOK
    if not url:
        return {"error": "Missing Make webhook URL"}
    try:
        response = requests.post(url, json=payload)
        return {"status": response.status_code, "response": response.text}
    except Exception as e:
        return {"error": str(e)}