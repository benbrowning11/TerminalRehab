"""Persistent user settings stored as JSON."""
import json
from pathlib import Path

_PATH = Path.home() / ".local" / "share" / "terminalrehab" / "settings.json"
_DEFAULTS = {
    "sound_enabled": True,
    "auto_advance": False,
    "prompt_on_timer": {
        "enabled": True,
        "climbing": True,
        "training_a": True,
        "training_b": True,
        "flex": True,
        "recovery": True,
        "presleep_general": True,
        "presleep_splits": True,
        "presleep_upper": True,
    },
    "prompt_on_completion": {
        "enabled": True,
        "climbing": True,
        "training_a": True,
        "training_b": True,
        "flex": True,
        "recovery": True,
        "presleep_general": True,
        "presleep_splits": True,
        "presleep_upper": True,
    },
}


def load() -> dict:
    try:
        data = json.loads(_PATH.read_text())
        result = {k: (dict(v) if isinstance(v, dict) else v) for k, v in _DEFAULTS.items()}
        for k, v in data.items():
            if isinstance(v, dict) and isinstance(result.get(k), dict):
                result[k].update(v)
            else:
                result[k] = v
        return result
    except Exception:
        return {k: (dict(v) if isinstance(v, dict) else v) for k, v in _DEFAULTS.items()}


def save(**kwargs) -> None:
    s = load()
    s.update(kwargs)
    try:
        _PATH.parent.mkdir(parents=True, exist_ok=True)
        _PATH.write_text(json.dumps(s))
    except Exception:
        pass
