import sys
from fireclip_generator import generate_fireclip_from_scenes
from prompt_to_scene import generate_scenes_from_prompt
from scene_parser import parse_scenes
from plugins.elevenlabs_plugin import generate_tts

prompt = sys.argv[1]
resolution = sys.argv[2]
tts_flag = sys.argv[3].lower() == "yes"

scene_dicts = generate_scenes_from_prompt(prompt, default_duration=5)
scenes = parse_scenes(scene_dicts)

audio_path = generate_tts(prompt) if tts_flag else None
generate_fireclip_from_scenes(scenes, resolution=resolution, audio_path=audio_path, silent=not tts_flag)