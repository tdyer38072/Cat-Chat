
import shutil

REQUIRED_TOOLS = {
    "ffmpeg": "Required for video/audio processing",
    "sox": "Used for audio trimming with Whisper",
    "git": "Used by trainer / repo sync tools",
    "sqlite3": "Required for memory DB",
    "tesseract": "Optional: OCR/image recognition"
}

def check_installed_tools():
    report = {}
    for tool, desc in REQUIRED_TOOLS.items():
        path = shutil.which(tool)
        report[tool] = {
            "installed": bool(path),
            "path": path or "not found",
            "purpose": desc
        }
    return report

if __name__ == "__main__":
    import json
    print(json.dumps(check_installed_tools(), indent=2))
