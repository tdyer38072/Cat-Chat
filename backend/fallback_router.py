
def fallback_to_plugin(tool_name):
    fallback_map = {
        "ffmpeg": "plugin.video.convert_audio",
        "sox": "plugin.audio.trim",
        "git": "plugin.tools.git_clone",
        "sqlite3": "plugin.db.remote_sqlite",
        "tesseract": "plugin.ocr.vision"
    }
    return fallback_map.get(tool_name, None)
