# Validates .zip file for resale
import zipfile
import os

def validate_zip(path):
    if not os.path.exists(path):
        return False, "File not found."
    if os.path.getsize(path) < 2048:
        return False, "File too small."
    with zipfile.ZipFile(path, 'r') as z:
        names = z.namelist()
        if not any(f.lower().endswith('.txt') and 'readme' in f.lower() for f in names):
            return False, "Missing README."
        if not any(f.lower().endswith(('.png', '.jpg')) for f in names):
            return False, "No image found."
    return True, ""
