# === drive_sync.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import os
import requests
import json

DEFAULT_BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080")

def run(payload):
    # Redirected to plugin-style run
    try:
        return get_backend_url(payload)
    except Exception as e:
        return {'error': str(e)}
    return user_url or DEFAULT_BACKEND_URL

def upload_file_to_backend(file_path, user_url=None):
    url = f"{get_backend_url(user_url)}/upload"
    with open(file_path, 'rb') as f:
        response = requests.post(url, files={"file": f})
    return response.json()

def write_memory_to_backend(data, user_url=None):
    url = f"{get_backend_url(user_url)}/memory/write"
    response = requests.post(url, json=data)
    return response.json()

def read_memory_from_backend(user_url=None):
    url = f"{get_backend_url(user_url)}/memory/read"
    response = requests.get(url)
    return response.json()