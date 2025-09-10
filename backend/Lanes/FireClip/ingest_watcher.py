
import os
import time
import json
import shutil
from fireclip_generator import generate_fireclip_from_scenes
from prompt_to_scene import generate_scenes_from_prompt
from scene_parser import parse_scenes
from plugins.elevenlabs_plugin import generate_tts

WATCH_FOLDER = "ingest"
PROCESSED_FOLDER = os.path.join(WATCH_FOLDER, "processed")
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

def process_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            job = json.load(f)

        prompt = job["prompt"]
        resolution = job.get("resolution", "720p")
        tts = job.get("tts", False)

        print(f"🎬 Processing: {file_path}")
        scene_dicts = generate_scenes_from_prompt(prompt, default_duration=5)
        scenes = parse_scenes(scene_dicts)

        audio_path = generate_tts(prompt) if tts else None
        generate_fireclip_from_scenes(scenes, resolution=resolution, audio_path=audio_path, silent=not tts)

        print(f"✅ Finished: {file_path}")

    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")

    finally:
        base = os.path.basename(file_path)
        shutil.move(file_path, os.path.join(PROCESSED_FOLDER, base))

def watch_loop():
    print("🕵️ FireClip ingest daemon started. Watching for jobs...")
    while True:
        for filename in os.listdir(WATCH_FOLDER):
            if filename.endswith(".json"):
                full_path = os.path.join(WATCH_FOLDER, filename)
                process_file(full_path)
        time.sleep(3)

if __name__ == "__main__":
    watch_loop()
