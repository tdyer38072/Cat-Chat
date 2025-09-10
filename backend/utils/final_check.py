# === final_check.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


# final_check.py
# CAT CHAT Production Audit Tool - Internal use only

import os
import socket

def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("localhost", port)) == 0

def run_final_check():
    results = []
    
    # Check platform
    platform = os.name
    results.append(f"✅ Platform: {platform}")

    # Port check
    used_ports = [p for p in [5000, 3000] if is_port_in_use(p)]
    if used_ports:
        results.append(f"⚠️ Port(s) in use: {used_ports} - consider dynamic fallback")
    else:
        results.append("✅ Default ports free")

    # File size check
    for fname in os.listdir("."):
        if fname.endswith(".py"):
            if os.path.getsize(fname) == 0:
                results.append(f"🚫 Empty file detected: {fname}")

    # Placeholder scan
    for fname in os.listdir("."):
        if fname.endswith(".py"):
            with open(fname, "r", encoding="utf-8") as f:
                content = f.read()
# 🗒️ Dev Note: if "# your code here" in content or "pass  # TODO" in content:
                    results.append(f"⚠️ Placeholder found in: {fname}")

    results.append("✅ Audit complete")
    return results
