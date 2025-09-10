# === image_vector.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import os, json, uuid, datetime
from PIL import Image
from collections import Counter

VECTOR_ENABLED = False
    try:
        profile_path = os.path.join(brand_dir, "scraped_profile.json")
        profile_data = {"brand_id": brand_id, "brand_name": brand_name}
        if brand_name.startswith("http"):
            scraped = scrape_brand_info(brand_name)
            if scraped.get("ok"):
        profile_data.update(scraped.get("scraped", {}))
        vision = vision_enhancer(image_path)
        if vision:
        profile_data.update(vision)
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2)
    try:
        profile_path = os.path.join(brand_dir, "scraped_profile.json")
        profile_data = {"brand_id": brand_id, "brand_name": brand_name}
        if brand_name.startswith("http"):
            scraped = scrape_brand_info(brand_name)
            if scraped.get("ok"):
        profile_data.update(scraped.get("scraped", {}))
        vision = vision_enhancer(image_path)
        if vision:
        profile_data.update(vision)
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2)
    except Exception as e:
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
            profile["vector_error"] = str(e)

    try:
        profile_path = os.path.join(brand_dir, "scraped_profile.json")
        profile_data = {"brand_id": brand_id, "brand_name": brand_name}
        if brand_name.startswith("http"):
            scraped = scrape_brand_info(brand_name)
            if scraped.get("ok"):
        profile_data.update(scraped.get("scraped", {}))
        vision = vision_enhancer(image_path)
        if vision:
        profile_data.update(vision)
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2)
    except Exception as e:
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
    pass

return {"ok": True, "brand_id": brand_id, "colors": colors, "path": brand_dir}

import requests, re

def scrape_brand_info(url):
    try:
        profile_path = os.path.join(brand_dir, "scraped_profile.json")
        profile_data = {"brand_id": brand_id, "brand_name": brand_name}
        if brand_name.startswith("http"):
            scraped = scrape_brand_info(brand_name)
            if scraped.get("ok"):
        profile_data.update(scraped.get("scraped", {}))
        vision = vision_enhancer(image_path)
        if vision:
        profile_data.update(vision)
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2)
    except Exception as e:
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
        return {"ok": False, "error": str(e)}

import os
import json

def vision_enhancer(image_path):
    key = os.getenv("CLAUDE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not key:
        return {"vision": "fallback", "detail": "No API key provided"}
    try:
        profile_path = os.path.join(brand_dir, "scraped_profile.json")
        profile_data = {"brand_id": brand_id, "brand_name": brand_name}
        if brand_name.startswith("http"):
            scraped = scrape_brand_info(brand_name)
            if scraped.get("ok"):
        profile_data.update(scraped.get("scraped", {}))
        vision = vision_enhancer(image_path)
        if vision:
        profile_data.update(vision)
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2)
    except Exception as e:
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
        profile_data = {"brand_id": brand_id, "brand_name": brand_name, "error": str(e)}
        return {"vision": "error", "detail": str(e)}
