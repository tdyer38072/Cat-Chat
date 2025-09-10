# === fly_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import os
import json
import subprocess
from datetime import datetime

BASE_SECRET_DIR = "secrets"
BASE_LOG_DIR = "logs"

def run(payload):
    # Redirected to plugin-style run
    try:
        return ensure_dir(payload)
    except Exception as e:
        return {'error': str(e)}
    if not os.path.exists(path):
        os.makedirs(path)

def save_user_fly_config(user_id, config):
    path = os.path.join(BASE_SECRET_DIR, user_id)
    ensure_dir(path)
    with open(os.path.join(path, "fly_config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

def load_user_fly_config(user_id):
    path = os.path.join(BASE_SECRET_DIR, user_id, "fly_config.json")
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def log_fly_result(user_id, output):
    ensure_dir(os.path.join(BASE_LOG_DIR, user_id))
    now = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(BASE_LOG_DIR, user_id, f"fly_log_{now}.txt")
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(output)

def fly_execute(payload):
    try:
        user_id = payload.get("user_id")
        overwrite = payload.get("overwrite", False)
        debug = payload.get("debug", False)

        if not user_id:
            return {"ok": False, "error": "Missing user_id"}

        fly_token = payload.get("fly_token")
        org_slug = payload.get("org_slug")
        app_name = payload.get("app_name")

        if not overwrite:
            saved = load_user_fly_config(user_id)
            if saved:
                fly_token = saved.get("fly_token", fly_token)
                org_slug = saved.get("org_slug", org_slug)
                app_name = saved.get("app_name", app_name)

        if not all([fly_token, org_slug, app_name]):
            return {"ok": False, "error": "Missing Fly credentials (token/org/app_name)"}

        task = payload.get("task", "deploy")
        target = payload.get("target", ".")  # default to current directory
        cmd = ["flyctl", task, "--app", app_name]

        if debug:
            cmd.append("--verbose")

        env = os.environ.copy()
        env["FLY_API_TOKEN"] = fly_token

        process = subprocess.run(
            cmd,
            cwd=target if os.path.isdir(target) else ".",
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        output = process.stdout + "\n" + process.stderr
        log_fly_result(user_id, output)

        if process.returncode == 0:
            save_user_fly_config(user_id, {
                "fly_token": fly_token,
                "org_slug": org_slug,
                "app_name": app_name
            })
            return {
                "ok": True,
                "message": f"✅ Fly task '{task}' completed.",
                "output": output if debug else None
            }
        else:
            return {
                "ok": False,
                "error": f"Flyctl failed with code {process.returncode}",
                "output": output if debug else None
            }

    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {str(e)}"}        