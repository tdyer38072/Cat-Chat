
import os
import json
import time
from fireclip_generator import generate_fireclip_from_json
from elevenlabs_plugin import synthesize_text_to_audio
from safe_exec_wrapper import safe_run

PROMPT_PATH = "sample_scenes.json"
LOG_PATH = "logs/fireclip_bot.py.log"
AUDIO_PATH = "output/voice.mp3"

def fireclip_main(payload):
    log_entry = f"[{time.ctime()}] Fireclip bot triggered\n"
    os.makedirs("logs", exist_ok=True)
    with open(LOG_PATH, "a") as log:
        log.write(log_entry)

    use_voice = payload.get("voiceover", False)
    silent = not use_voice

    if use_voice:
        with open(PROMPT_PATH, "r", encoding="utf-8") as f:
            scenes = json.load(f)
            full_text = "\n".join([s.get("text", "") for s in scenes])
        synthesize_text_to_audio(full_text, output_path=AUDIO_PATH)
    
    result_path = generate_fireclip_from_json(PROMPT_PATH, silent=silent)
    return {"status": "complete", "output": result_path}

if __name__ == "__main__":
    # Direct run
    result = fireclip_main({"voiceover": False})
    print("✅ Fireclip finished:", result)
else:
    # Run via agent
    def run(payload):
        return safe_run(fireclip_main, payload)
