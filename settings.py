"""Persistent user settings stored as JSON."""
import json
from pathlib import Path

_PATH = Path.home() / ".local" / "share" / "terminalrehab" / "settings.json"
_DEFAULTS = {"sound_enabled": True, "auto_advance": False}


def load() -> dict:
    try:
        data = json.loads(_PATH.read_text())
        return {**_DEFAULTS, **data}
    except Exception:
        return dict(_DEFAULTS)


def save(**kwargs) -> None:
    s = load()
    s.update(kwargs)
    try:
        _PATH.parent.mkdir(parents=True, exist_ok=True)
        _PATH.write_text(json.dumps(s))
    except Exception:
        pass
