
import os
import json
from datetime import datetime

def run(payload):
    log = []
    try:
        def log_step(msg):
            log.append(msg)
            print("[FRONTEND] " + msg)

        src_path = "./client/src"
        frontend_map = {}

        if not os.path.exists(src_path):
            log_step("⚠️ /client/src not found")
            return {"status": "error", "log": log, "message": "/client/src missing"}

        for root, dirs, files in os.walk(src_path):
            for name in files:
                if name.endswith((".jsx", ".js")):
                    rel_path = os.path.relpath(os.path.join(root, name), start=src_path)
                    component_name = name.replace(".jsx", "").replace(".js", "")
                    frontend_map[component_name] = {
                        "path": rel_path.replace('\\', '/'),
                        "last_modified": datetime.utcfromtimestamp(os.path.getmtime(os.path.join(root, name))).isoformat()
                    }

        gui_memory = {
            "updated": datetime.utcnow().isoformat(),
            "components": frontend_map
        }

        with open("gui_memory.json", "w", encoding="utf-8") as f:
            json.dump(gui_memory, f, indent=2)

        log_step(f"✅ {len(frontend_map)} frontend components indexed")
        return {
            "status": "✅ GUI relinked",
            "components_found": len(frontend_map),
            "log": log
        }
    except Exception as e:
        return {"status": "❌ Relinker error", "error": str(e), "log": log}
