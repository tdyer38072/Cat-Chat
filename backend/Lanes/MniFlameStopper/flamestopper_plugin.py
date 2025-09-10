# FlameStopper Plugin
from exporter import export_outputs

def run_flamestopper(inputs):
    topic = inputs.get("topic", "your message")
    tone = inputs.get("tone", "Bold")
    style = inputs.get("style", "1-liner")
    count = int(inputs.get("count", 5))

    emoji_map = {
        "Bold": "🔥",
        "Curious": "👀",
        "Emotional": "😭",
        "Controversial": "😳",
        "Funny": "😂"
    }
    emoji = emoji_map.get(tone, "🔥")

    lines = [f"{emoji} Scroll-stopper line {i+1} about {topic}" for i in range(count)]
    result = {
        "title": f"{count} {tone} Scroll-Stopping Captions for '{topic}'",
        "lines": lines
    }
    return export_outputs(result, inputs)
