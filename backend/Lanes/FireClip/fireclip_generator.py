# fireclip_generator.py — Core FireClip engine

import os
from moviepy import concatenate_videoclips, AudioFileClip
from video_builder import build_clip_for_scene
from scene_parser import Scene

OUTPUT_DIR = "output"

def generate_fireclip_from_scenes(scenes, resolution="720p", silent=True, audio_path=None):
    clips = []
    for i, scene in enumerate(scenes):
        clip = build_clip_for_scene(scene, index=i, resolution=resolution)
        clips.append(clip)

    final = concatenate_videoclips(clips, method="compose")

    if not silent and audio_path and os.path.exists(audio_path):
        audio = AudioFileClip(audio_path)
        final = final.set_audio(audio)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_filename = "fireclip_output.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    final.write_videofile(output_path, fps=24, codec="libx264", audio=not silent, verbose=False, logger=None)

    return output_path

# CLI entry point (for testing)
if __name__ == "__main__":
    from prompt_to_scene import generate_scenes_from_prompt

    prompt_text = "This is a test scene for FireClip"
    scenes = generate_scenes_from_prompt(prompt_text)

    print(f"⚙️  Generating {len(scenes)} scenes...")
    result = generate_fireclip_from_scenes(scenes, silent=True)
    print("✅ Output saved to:", result)
