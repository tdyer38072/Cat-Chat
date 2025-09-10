
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from builder_daemon import build_project

app = Flask(__name__)
CORS(app)

BUILD_DIR = "builds"
os.makedirs(BUILD_DIR, exist_ok=True)

@app.route("/generate", methods=["POST"])
def generate():
    spec = request.get_json()
    result = build_project(spec, BUILD_DIR)
    if result.get("status") == "ok":
        return jsonify(result)
    return jsonify(result), 400

@app.route("/firelane/pyrobot", methods=["POST"])
def firelane_pyrobot():
    spec = request.get_json()
    result = build_project(spec, BUILD_DIR)
    if result.get("status") == "ok":
        return jsonify(result)
    return jsonify(result), 400

@app.route("/builds/<filename>", methods=["GET"])
def download(filename):
    return send_file(os.path.join(BUILD_DIR, filename), as_attachment=True)

if __name__ == "__main__":
    app.run(port=5001)
