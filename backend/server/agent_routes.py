
from flask import Blueprint, request, jsonify, send_from_directory
import subprocess, os, json

agent_bp = Blueprint("agent_bp", __name__)

BOT_DIR = "bots"
LOG_DIR = "logs"
REGISTRY_PATH = "bots_config/bot_registry.json"

@agent_bp.route("/run-bot")
def run_bot():
    bot_name = request.args.get("name")
    if not bot_name:
        return {"error": "Missing bot name"}, 400
    try:
        subprocess.Popen(["python", f"{BOT_DIR}/{bot_name}.py"])
        return {"status": "started", "bot": bot_name}
    except Exception as e:
        return {"error": str(e)}, 500

@agent_bp.route("/save-bot-registry", methods=["POST"])
def save_bot_registry():
    try:
        data = request.get_json()
        with open(REGISTRY_PATH, "w") as f:
            json.dump(data, f, indent=2)
        return {"status": "saved"}
    except Exception as e:
        return {"error": str(e)}, 500

@agent_bp.route("/logs/<path:filename>")
def serve_log(filename):
    return send_from_directory(LOG_DIR, filename)
