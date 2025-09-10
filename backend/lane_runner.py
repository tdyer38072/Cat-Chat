# === lane_runner.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import json
import threading
import subprocess
import time
import os

with open('cat_chat_settings.json', 'r') as f:
    settings = json.load(f)

MAX_LANES = settings.get('max_lanes', 1)
FLASK_SERVERS = settings.get('servers', ['http://localhost:5000'])

LANE_WEIGHTS = {'light': 1, 'medium': 2, 'heavy': 3}
CURRENT_USAGE = 0
USAGE_LOCK = threading.Lock()

LANES_DIR = os.path.join("Lanes")

def run_lane(lane_id):
    """Load lane config from Lanes/ and execute it."""
    global CURRENT_USAGE
    lane_path = os.path.join(LANES_DIR, lane_id, f"{lane_id}.json")  # changed from backend/Lanes

    if not os.path.exists(lane_path):
        print(f"❌ Lane config not found: {lane_path}")
        return {"error": "Lane config missing"}

    with open(lane_path, 'r') as f:
        lane = json.load(f)

    weight = LANE_WEIGHTS.get(lane.get('task_weight', 'light'), 1)
    target_plugin = lane.get('plugin')
    payload = lane.get('payload', {})

    def run():
        global CURRENT_USAGE
        try:
            print(f"🚀 Running {lane['name']} on plugin {target_plugin}...")
            subprocess.run([
                "curl", "-X", "POST",
                f"{FLASK_SERVERS[0]}/plugins/call/{target_plugin}",
                "-H", "Content-Type: application/json",
                "-d", json.dumps(payload)
            ])
        finally:
            with USAGE_LOCK:
                CURRENT_USAGE -= weight

    with USAGE_LOCK:
        if CURRENT_USAGE + weight <= MAX_LANES:
            CURRENT_USAGE += weight
            threading.Thread(target=run).start()
        else:
            print("⚠️ Lane system busy. Please wait or upgrade your tier.")
            return {"error": "System busy"}

    return {"status": f"Lane {lane_id} started"}