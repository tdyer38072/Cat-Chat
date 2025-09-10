from typing import Tuple
from moviepy import (
    ImageClip,
    ColorClip,
    AudioFileClip,
    CompositeVideoClip,
    TextClip
)
from scene_parser import Scene

def build_clip_for_scene(scene: Scene, resolution: str = "1080p", index: int = 0):
    if resolution == "1080p":
        size = (1920, 1080)
    elif resolution == "720p":
        size = (1280, 720)
    else:
        size = (1280, 720)

    W, H = size
    duration = scene.duration or 5.0

    # Background
    if scene.image_path:
        bg = ImageClip(scene.image_path).with_duration(duration)
        bg = bg.resize(height=H) if bg.size[0] / bg.size[1] < W / H else bg.resize(width=W)
        bg = bg.on_color(size=size, color=(0, 0, 0), pos=("center", "center"))
    else:
        bg = ColorClip(size=size, color=(10, 10, 10)).with_duration(duration)

    layers = [bg]

    if scene.text:
        txt = TextClip(
            scene.text,
            font_size=64,
            color="white",
            stroke_width=2,
            stroke_color="black",
            method="caption",
            size=(int(W * 0.9), None)
        ).set_position("center").with_duration(duration)
        txt = txt.fadein(0.4).fadeout(0.4)
        layers.append(txt)

    clip = CompositeVideoClip(layers).with_duration(duration)
    clip = clip.fadein(0.5).fadeout(0.5)

    if scene.audio_path:
        try:
            audio = AudioFileClip(scene.audio_path)
            clip = clip.set_audio(audio)
        except Exception:
            pass

    return clip