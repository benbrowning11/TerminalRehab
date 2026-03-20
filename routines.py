"""
Loads and assembles routine data from the data/ directory.

Exercises are defined once in data/exercises.json.
Routines and bonus sections reference exercises by ID, with optional field overrides:

  "exercise_id"                      → use canonical definition as-is
  {"ref": "exercise_id", "sets": …}  → override specific fields

Exports: ROUTINES, BONUS_SECTIONS, CYCLE, PRESLEEP_TYPES, DAY_ORDER, REST_INFO, CYCLE_LABELS
"""

import json
from pathlib import Path

_DATA = Path(__file__).parent / "data"


def _load(path):
    with open(path) as f:
        return json.load(f)


def _resolve_exercise(ref, library):
    """Merge an exercise ref (string or override dict) with the library entry."""
    if isinstance(ref, str):
        key = ref
        overrides = {}
    else:
        key = ref["ref"]
        overrides = {k: v for k, v in ref.items() if k != "ref"}

    if key not in library:
        raise KeyError(f"Exercise not found in library: {key!r}")

    return {**library[key], **overrides}


def _resolve_section(raw_section, library):
    return {
        "title": raw_section["title"],
        "time": raw_section["time"],
        "exercises": [_resolve_exercise(ref, library) for ref in raw_section["exercises"]],
    }


def _build():
    library = _load(_DATA / "exercises.json")

    bonus_sections = {
        key: _resolve_section(section, library)
        for key, section in _load(_DATA / "bonus_sections.json").items()
    }

    routines = {}
    for path in sorted((_DATA / "routines").glob("*.json")):
        raw = _load(path)
        entry = {
            "label":    raw["label"],
            "subtitle": raw["subtitle"],
            "icon":     raw["icon"],
            "color":    raw["color"],
            "sections": [_resolve_section(s, library) for s in raw["sections"]],
        }
        if "bonus" in raw:
            entry["bonus"] = raw["bonus"]
        routines[path.stem] = entry

    config = _load(_DATA / "config.json")
    return routines, bonus_sections, config


ROUTINES, BONUS_SECTIONS, _config = _build()

CYCLE         = _config["cycle"]
PRESLEEP_TYPES = _config["presleep_types"]
DAY_ORDER     = _config["day_order"]
REST_INFO     = _config["rest_info"]
CYCLE_LABELS  = _config["cycle_labels"]
