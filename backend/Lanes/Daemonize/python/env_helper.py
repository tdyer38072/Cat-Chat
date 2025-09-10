import os
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent / ".env"

def load_env():
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.strip().startswith("#"):
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip())
    return dict(os.environ)

def save_keys(openai_key=None, anthropic_key=None, flamewriter_upgrade_url=None):
    lines = []
    if openai_key:
        lines.append(f"OPENAI_API_KEY={openai_key}")
    if anthropic_key:
        lines.append(f"ANTHROPIC_API_KEY={anthropic_key}")
    if flamewriter_upgrade_url:
        lines.append(f"FLAMEWRITER_UPGRADE_URL={flamewriter_upgrade_url}")
    if lines:
        ENV_PATH.write_text("\n".join(lines), encoding="utf-8")
    return True
