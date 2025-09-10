# === synthesia_api.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import requests

def run(payload):
    # Redirected to plugin-style run
    try:
        return generate_synthesia_video(payload)
    except Exception as e:
        return {'error': str(e)}
    url = "https://api.synthesia.io/v1/videos"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "title": "Scripted Video",
        "input": [{"scriptText": script_text}],
        "voice": "en-US",
        "avatar": "anna"
    }
    response = requests.post(url, headers=headers, json=data)
    return response.json()