# === container_runner.py ===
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



import subprocess
import os

def run_plugin_in_container(plugin_file, use_fly=False):
    if use_fly:
        print("🛫 Fly deploy not implemented yet")
        return {"status": "pending", "note": "Fly option to be handled separately."}
    else:
        print(f"🐳 Running {plugin_file} in Docker container")
        cmd = [
            "docker", "run", "--rm",
            "-v", f"{os.getcwd()}:/app",
            "python:3.10",
            "python", f"/app/plugins/{plugin_file}"
        ]
        try:
            try:
    subprocess.run(cmd, check=True)
            return {"status": "success"}
        except subprocess.CalledProcessError as e:
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    print("Usage: run_plugin_in_container('flamewriter_plugin.py')")
