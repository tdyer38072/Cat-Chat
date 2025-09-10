# FlameThrower Plugin
from exporter import export_outputs

def run_flamethrower(inputs):
    product = inputs.get("product", "your offer")
    niche = inputs.get("niche", "general")
    audience = inputs.get("audience", "creators")
    goal = inputs.get("goal", "engagement")
    tone = inputs.get("tone", "Bold")

    result = {
        "product": product,
        "niche": niche,
        "audience": audience,
        "goal": goal,
        "tone": tone,
        "hook": f"🔥 Stop scrolling if you're into {niche}!",
        "subheadline": f"This is built for {audience} who want more {goal}.",
        "pitch": f"{product} helps {audience} get better {goal} with less time.",
        "cta_1": "👉 Try it now — you’ll see the difference.",
        "cta_2": "💥 Save this if it hits!",
        "cta_3": "🔗 Tap to unlock your next win.",
        "hashtags": "#creator #marketing #flame #contenttips #2024growth",
        "tagline": "🔥 Built for creators who want more."
    }

    return export_outputs(result, inputs)
