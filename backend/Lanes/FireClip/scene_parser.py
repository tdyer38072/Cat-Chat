# scene_parser.py
from dataclasses import dataclass
from typing import Optional, List, Union

@dataclass
class Scene:
    id: str
    text: Optional[str] = ""
    image_path: Optional[str] = None
    audio_path: Optional[str] = None
    duration: float = 5.0

def parse_scenes(source: Union[str, List[dict]]) -> List[Scene]:
    """Converts prompt or list of dicts into Scene objects."""
    scenes: List[Scene] = []

    if isinstance(source, str):
        scenes.append(Scene(id="scene1", text=source.strip()))
        return scenes

    for i, s in enumerate(source, start=1):
        scenes.append(Scene(
            id=s.get("id", f"scene{i}"),
            text=s.get("text", ""),
            image_path=s.get("image_path"),
            audio_path=s.get("audio_path"),
            duration=float(s.get("duration", 5.0))
        ))

    return scenes
