
# canva_lane.py

from zipmaker import make_template_zip
from fueldrop_uploader import push_to_gumroad

def run_firelane(config):
    mode = config.get("mode", "lite").lower()
    topic = config.get("topic", "")
    output_format = config.get("output_format", "social")
    platform = config.get("platform", "canva")

    assets = []
    steps_taken = []
    cta = ""
    zip_path = None

    if mode == "lite":
        title = f"🔥 Canva Title for: {topic}"
        headline = f"Big results. Small effort. {topic.title()} made simple."
        cta = "Try it now!"
        steps_taken.append("Generated title and CTA")
        assets.extend([
            {"type": "text", "label": "Title", "content": title},
            {"type": "text", "label": "Headline", "content": headline},
            {"type": "text", "label": "CTA", "content": cta}
        ])

    elif mode == "inferno":
        title = f"🔥 [Pro] Canva Inferno Title: {topic.upper()}"
        hook = f"Everyone's talking about {topic}... and here's why it works."
        social_script = f"Want to dominate {topic}? Start with this Canva set..."
        voiceover_script = f"Introducing Canva Inferno — your secret weapon for {topic}."

        templates = [
            f"https://www.canva.com/design/premium-template-{topic}-1",
            f"https://www.canva.com/design/premium-template-{topic}-2",
            f"https://www.canva.com/design/premium-template-{topic}-3",
            f"https://www.canva.com/design/premium-template-{topic}-video"
        ]

        steps_taken.extend([
            "Generated title",
            "Added hook",
            "Created voiceover",
            "Formatted social post",
            "Generated Canva ZIP pack"
        ])

        zip_path = make_template_zip(topic, templates)

        metadata = {
            "title": f"{topic.title()} Promo Pack",
            "description": f"Editable Canva templates for {topic} sellers.",
            "price": 15,
            "slug": f"{topic}-templates"
        }

        push_result = push_to_gumroad(zip_path, metadata)
        steps_taken.append("Pushed to Gumroad via FuelDrop")

        assets.extend([
            {"type": "text", "label": "Title", "content": title},
            {"type": "text", "label": "Hook", "content": hook},
            {"type": "text", "label": "Script", "content": social_script},
            {"type": "text", "label": "Voiceover", "content": voiceover_script},
            {"type": "url", "label": "Download", "content": zip_path},
            {"type": "json", "label": "FuelDrop Meta", "content": push_result}
        ])

        cta = "Check out the Canva kit now"

    else:
        return {"status": "error", "message": f"Unknown mode: {mode}"}

    return {
        "status": "success",
        "mode": mode,
        "topic": topic,
        "platform": platform,
        "steps": steps_taken,
        "assets": assets,
        "cta": cta,
        "download": zip_path if zip_path else None
    }
