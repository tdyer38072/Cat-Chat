# FuelDrop Plugin
from validator import validate_zip
from uploader import push_to_gumroad

def run_fueldrop(inputs):
    file_path = inputs.get("zip_path")
    metadata = inputs.get("metadata", {})
    is_valid, reason = validate_zip(file_path)
    if not is_valid:
        return {"status": "❌ Invalid", "error": reason}
    result = push_to_gumroad(file_path, metadata)
    return result
