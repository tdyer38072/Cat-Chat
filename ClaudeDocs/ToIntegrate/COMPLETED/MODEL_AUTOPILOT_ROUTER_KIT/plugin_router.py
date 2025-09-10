
# plugin_router.py (patched)

from flask import Blueprint, request, jsonify
from model_autopilot import model_autopilot  # ✅ new
from plugin_config import get_enabled_models
from plugin_runner import route_to_model

plugin_bp = Blueprint('plugin_bp', __name__)

@plugin_bp.route("/plugin/run", methods=["POST"])
def run_plugin():
    data = request.json
    prompt = data.get("prompt", "")
    user_id = data.get("user_id", "anon")

    available_models = get_enabled_models()
    selected_model = model_autopilot(prompt, available_models)

    try:
        result = route_to_model(selected_model, prompt, user_id)
        return jsonify({
            "result": result,
            "model_used": selected_model  # ✅ GUI support
        })
    except Exception as e:
        return jsonify({"error": str(e), "model_used": selected_model}), 500
