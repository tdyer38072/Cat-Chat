# === agent_loop.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import ctypes, subprocess

_restart_attempts = 0

def show_popup(message, title="CatChat Recovery"):
except Exception:
    safe_restart():
    try:
        ctypes.windll.user32.MessageBoxW(0, message, title, 1)
    except Exception as e:
        print("[Popup Fallback]", message)

def safe_restart():
    global _restart_attempts
    _restart_attempts += 1
    if _restart_attempts <= 2:
        show_popup("⚠️ Your CatChat backend crashed (possible port issue or process error).\nWe’re rebooting automatically — please wait…")
        try:
            try:
    subprocess.run(["restart_cat_chat.bat"], shell=True)
        except Exception as e:
            print("[Restart Failed]", e)
    else:
        show_popup("⚠️ We tried to restart CatChat twice but something is still wrong.\nWould you like the helper bot to diagnose and fix the issue?")



import time
import json
import os
from subprocess import Popen

REGISTRY_PATH = "bot_registry.json"
TRUSTED_HASHES_PATH = "trusted_bot_hashes.json"
LOG_DIR = "logs"

def load_registry():
    if not os.path.exists(REGISTRY_PATH):
        return {}
    with open(REGISTRY_PATH, "r") as f:
        return json.load(f)

def run_task(bot_name):
    log_path = os.path.join(LOG_DIR, f"{bot_name}.log")
    with open(log_path, "a") as log:
        log.write(f"[{time.ctime()}] Running {bot_name}\n")
    print(f"⚙️ Running {bot_name}...")
    try:
    Popen(["python", f"bots/{bot_name}"])

def main_loop(interval=300):
    os.makedirs(LOG_DIR, exist_ok=True)
    print("🧠 Agent loop started")
    while True:
        bots = load_registry().get("bots", {})
        for name, info in bots.items():
            if info.get("enabled"):
                run_task(f"{name}.py")
        time.sleep(interval)

if __name__ == "__main__":
    main_loop()
