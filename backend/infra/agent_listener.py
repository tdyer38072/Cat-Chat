# === agent_listener.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


import threading
import time
import os
import json

class AgentListener:
    def __init__(self, memory_path="memory.json", trigger_file="agent_trigger.json"):
        self.memory_path = memory_path
        self.trigger_file = trigger_file
        self.last_command = None

    def load_memory(self):
        try:
            if os.path.exists(self.memory_path):
                with open(self.memory_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[AgentListener] Failed to load memory: {e}")
        return {}

    def check_trigger_file(self):
        if os.path.exists(self.trigger_file):
            with open(self.trigger_file, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    cmd = data.get("command")
                    if cmd and cmd != self.last_command:
                        self.last_command = cmd
                        return cmd
                except:
                    pass
        return None

    def run_loop(self):
        print("👂 AgentListener started.")
        while True:
            cmd = self.check_trigger_file()
            if cmd:
                print(f"🟡 TRIGGER: {cmd}")
                os.system(f'curl -X POST http://localhost:8080/run/{cmd} -H "Content-Type: application/json" -d "{{\\"access_tokens\\":\\"CATCHATPRO2025\\"}}"')
            time.sleep(5)

def start_listener():
    listener = AgentListener()
    thread = threading.Thread(target=listener.run_loop, daemon=True)
    thread.start()
    return listener
