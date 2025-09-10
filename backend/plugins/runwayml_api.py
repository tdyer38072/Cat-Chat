# === runwayml_api.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import requests

def run(payload):
    # Redirected to plugin-style run
    try:
        return generate_runway_video(payload)
    except Exception as e:
        return {'error': str(e)}
    url = "https://api.runwayml.com/v1/generate"
    headers = {"Authorization": f"Bearer {api_key}"}
    data = {"prompt": prompt}
    response = requests.post(url, headers=headers, json=data)
    return response.json()