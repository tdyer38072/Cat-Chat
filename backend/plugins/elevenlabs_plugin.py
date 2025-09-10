# === elevenlabs_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

# elevenlabs_plugin.py — FireKit ElevenLabs TTS plugin with .env support

import requests
import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file if available

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
DEFAULT_VOICE_ID = "EXAVITQu4vr4xnSDxMaL"  # Rachel voice
TTS_ENDPOINT = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

HEADERS = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json"
}

def run(payload):
    # Redirected to plugin-style run
    try:
        return generate_tts(payload)
    except Exception as e:
        return {'error': str(e)}
    if not ELEVENLABS_API_KEY:
        raise ValueError("❌ ELEVENLABS_API_KEY not set in .env or environment.")

    payload = {
        "text": text,
        "voice_settings": {
            "stability": 0.4,
            "similarity_boost": 0.75
        }
    }

    url = TTS_ENDPOINT.format(voice_id=voice_id)
    response = requests.post(url, json=payload, headers=HEADERS)

    if response.status_code != 200:
        raise Exception(f"ElevenLabs API failed: {response.status_code} — {response.text}")

    with open(output_path, "wb") as f:
        f.write(response.content)

    return output_path