"""
Loads and assembles routine data from the data/ directory.

Exercises are defined in data/exercises/<id>.json with structured fields:
  sets (int), duration (int|null, seconds per set), reps (int|null),
  rep_duration (int|null, seconds to hold each rep),
  rest (int|null, seconds between sets),
  rest_between_reps (int|null, seconds between reps within a set),
  rest_between_sides (int|null, seconds between left and right sides),
  sides (bool), display (str|null), name, detail, why.

Routines in data/routines/<id>.json reference exercises by ID with optional
field overrides. Only these fields may be overridden:
  sets, duration, rep_duration, reps, rest, rest_between_reps,
  rest_between_sides, sides, display, detail, why

Exports: ROUTINES, BONUS_SECTIONS, CYCLE, PRESLEEP_TYPES, DAY_ORDER, REST_INFO,
         CYCLE_LABELS, exercise_sets_display
"""

import json
import pickle
from pathlib import Path

_DATA = Path(__file__).parent / "data"
_CACHE = Path(__file__).parent / ".cache" / "routines.pkl"


def _source_mtimes():
    files = (
        list((_DATA / "exercises").glob("*.json"))
        + list((_DATA / "routines").glob("*.json"))
        + [_DATA / "bonus_sections.json", _DATA / "config.json"]
    )
    return max(f.stat().st_mtime for f in files if f.exists())


def _cache_valid():
    return _CACHE.exists() and _CACHE.stat().st_mtime >= _source_mtimes()

_REQUIRED_EXERCISE_FIELDS = {"name", "detail", "why"}
_ALLOWED_OVERRIDES = {
    "sets", "duration", "rep_duration", "reps",
    "rest", "rest_between_reps", "rest_between_sides",
    "sides", "display", "detail", "why",
}


def _load(path):
    with open(path) as f:
        return json.load(f)


def _load_exercises(data_dir):
    library = {}
    ex_dir = data_dir / "exercises"
    if not ex_dir.is_dir():
        raise FileNotFoundError(f"Exercises directory not found: {ex_dir}")
    for path in sorted(ex_dir.glob("*.json")):
        ex = _load(path)
        _validate_exercise(path.stem, ex)
        library[path.stem] = ex
    return library


def _validate_exercise(key, ex):
    missing = _REQUIRED_EXERCISE_FIELDS - ex.keys()
    if missing:
        raise ValueError(f"Exercise {key!r} is missing required fields: {sorted(missing)}")
    int_or_null_fields = (
        "sets", "duration", "rep_duration", "reps",
        "rest", "rest_between_reps", "rest_between_sides",
    )
    for field in int_or_null_fields:
        if field in ex and ex[field] is not None and not isinstance(ex[field], int):
            raise ValueError(f"Exercise {key!r}: field {field!r} must be int or null, got {ex[field]!r}")
    if "sides" in ex and not isinstance(ex.get("sides"), bool):
        raise ValueError(f"Exercise {key!r}: field 'sides' must be bool, got {ex['sides']!r}")


def _resolve_exercise(ref, library):
    """Merge an exercise ref (string or override dict) with the library entry."""
    if isinstance(ref, str):
        key, overrides = ref, {}
    else:
        key = ref["ref"]
        overrides = {k: v for k, v in ref.items() if k != "ref"}
        invalid = set(overrides) - _ALLOWED_OVERRIDES
        if invalid:
            raise ValueError(
                f"Exercise ref {key!r}: invalid override fields: {sorted(invalid)}. "
                f"Allowed: {sorted(_ALLOWED_OVERRIDES)}"
            )

    if key not in library:
        raise KeyError(
            f"Exercise {key!r} not found. "
            f"Available: {sorted(library)}"
        )

    return {**library[key], **overrides}


def _resolve_section(raw_section, library):
    return {
        "title": raw_section["title"],
        "time": raw_section["time"],
        "exercises": [_resolve_exercise(ref, library) for ref in raw_section["exercises"]],
    }


def exercise_sets_display(ex):
    """Generate a human-readable sets/reps/duration string for display."""
    if ex.get("display"):
        return ex["display"]
    sets = ex.get("sets") or 1
    duration = ex.get("duration")
    rep_duration = ex.get("rep_duration")
    reps = ex.get("reps")
    sides = ex.get("sides", False)
    side_label = "/side" if sides else ""

    if duration:
        mins, secs = divmod(duration, 60)
        if mins and not secs:
            dur_str = f"{mins} min"
        else:
            dur_str = f"{duration}s"
        if sets > 1:
            return f"{sets}×{dur_str}{side_label}"
        else:
            return f"{dur_str}{side_label}"
    elif rep_duration and reps:
        rep_str = f"{reps}×{rep_duration}s{side_label}"
        if sets > 1:
            return f"{sets}×{rep_str}"
        return rep_str
    elif reps:
        if sets > 1:
            return f"{sets}×{reps}{side_label}"
        else:
            return f"{reps}{side_label}"
    return None


def _build():
    library = _load_exercises(_DATA)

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


def _build_cached():
    if _cache_valid():
        with open(_CACHE, "rb") as f:
            return pickle.load(f)
    result = _build()
    _CACHE.parent.mkdir(exist_ok=True)
    with open(_CACHE, "wb") as f:
        pickle.dump(result, f)
    return result


ROUTINES, BONUS_SECTIONS, _config = _build_cached()

CYCLE          = _config["cycle"]
PRESLEEP_TYPES = _config["presleep_types"]
DAY_ORDER      = _config["day_order"]
REST_INFO      = _config["rest_info"]
CYCLE_LABELS   = _config["cycle_labels"]
