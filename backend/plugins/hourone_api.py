# === hourone_api.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import requests

def run(payload):
    # Redirected to plugin-style run
    try:
        return generate_hourone_video(payload)
    except Exception as e:
        return {'error': str(e)}
    url = "https://api.hourone.ai/v1/create"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {"text": prompt}
    response = requests.post(url, headers=headers, json=data)
    return response.json()