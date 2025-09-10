# === safe_exec_wrapper.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

def safe_run(func, payload):
    if not isinstance(payload, dict):
        return {"error": "Invalid payload"}
    if payload.get("safe_mode") is False:
        return {"error": "Unsafe execution blocked"}
    try:
        return func(payload)
    except Exception as e:
        return {"error": str(e)}