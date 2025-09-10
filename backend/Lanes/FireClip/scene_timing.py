# scene_timing.py — FireClip auto duration estimator

import math

def estimate_duration(text: str, scene_type: str = "text") -> float:
    """Estimate duration based on word count and scene type."""
    word_count = len(text.split())

    # Base duration (defaults)
    if scene_type == "hook":
        return 2.0
    elif scene_type == "cta":
        return 1.5

    # Value / body scenes
    duration = 1.2 + 0.25 * word_count  # ~250ms per word
    duration = round(min(duration, 5.0), 2)  # Clamp max to 5s
    return max(duration, 1.5)  # Minimum readable time
