
# prompt_to_scene.py — patched for GUI compatibility and default_duration

def generate_scenes_from_prompt(prompt_text, format_type="Reel", default_duration=5):
    """
    Generate scenes from a prompt string.
    :param prompt_text: Full script or scene directions as a string
    :param format_type: Format type e.g., 'Reel', 'Ad', 'Short'
    :param default_duration: Default duration in seconds per scene if not calculated
    :return: List of scene dictionaries
    """
    lines = [line.strip() for line in prompt_text.split("\n") if line.strip()]
    scenes = []

    for i, line in enumerate(lines):
        scene = {
            "scene_id": i + 1,
            "text": line,
            "duration": default_duration,
            "format": format_type,
        }
        scenes.append(scene)

    return scenes
