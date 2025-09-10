# === brand_image_route.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


# brand_image_route.py
import os
from flask import Blueprint, request, jsonify

brand_bp = Blueprint('brand_bp', __name__)

@brand_bp.route('/brand/upload', methods=['POST'])
def upload_brand_image():
    image = request.files.get("image")
    if not image:
        return jsonify({"error": "No image uploaded"}), 400

    filepath = os.path.join("brand_uploads", image.filename)
    os.makedirs("brand_uploads", exist_ok=True)
    image.save(filepath)

    # Placeholder: Call Gemini or fallback extractor here
    extracted = {
        "dominant_color": "#AABBCC",
        "font_guess": "Roboto",
        "mood": "Modern, Clean"
    }

    with open("brand_vector.json", "w") as f:
        import json
        json.dump(extracted, f, indent=2)

    return jsonify({"status": "Image uploaded and analyzed", "brand": extracted})
