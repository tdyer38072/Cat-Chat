# === blaze_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import json

def run(payload):
    # Redirected to plugin-style run
    try:
        return run_blaze_campaign(payload)
    except Exception as e:
        return {'error': str(e)}
    # Input: {platform, post_type, caption, asset}
    try:
        platform = input_data.get("platform", "Instagram")
        post_type = input_data.get("post_type", "Image")
        caption = input_data.get("caption", "")
        asset = input_data.get("asset", "")

        campaign = {
            "platform": platform,
            "type": post_type,
            "caption": caption,
            "asset": asset,
            "status": "ready",
            "export": f"{platform.lower()}_{post_type.lower()}_campaign.json"
        }

        os.makedirs("output", exist_ok=True)
        with open(f"output/{campaign['export']}", "w") as f:
            json.dump(campaign, f, indent=2)

        return {"success": True, "campaign": campaign}

    except Exception as e:
        return {"error": str(e)}