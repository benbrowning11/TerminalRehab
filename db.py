import sqlite3
import os
from pathlib import Path
from datetime import datetime

DB_PATH = Path(os.environ.get("TERMINALREHAB_DB", Path.home() / ".local" / "share" / "terminalrehab" / "terminalrehab.db"))


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS completed_days (
            date TEXT NOT NULL,
            day_type TEXT NOT NULL,
            completed_at TEXT NOT NULL,
            cycle_index INTEGER,
            PRIMARY KEY (date, day_type)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS checked_exercises (
            id TEXT PRIMARY KEY,
            checked INTEGER NOT NULL DEFAULT 1
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            date TEXT PRIMARY KEY,
            day_type TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS exercise_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            day_type TEXT NOT NULL,
            exercise_name TEXT NOT NULL,
            flagged INTEGER NOT NULL DEFAULT 0,
            effort INTEGER,
            note TEXT,
            logged_at TEXT NOT NULL,
            UNIQUE (date, day_type, exercise_name)
        )
    """)
    conn.commit()
    _migrate(conn)
    return conn


def _migrate(conn):
    """Migrate completed_days to composite PK (date, day_type) if needed."""
    info = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='completed_days'"
    ).fetchone()
    if info and "PRIMARY KEY (date, day_type)" not in info[0]:
        conn.execute("ALTER TABLE completed_days RENAME TO completed_days_old")
        conn.execute("""
            CREATE TABLE completed_days (
                date TEXT NOT NULL,
                day_type TEXT NOT NULL,
                completed_at TEXT NOT NULL,
                cycle_index INTEGER,
                PRIMARY KEY (date, day_type)
            )
        """)
        conn.execute(
            "INSERT OR IGNORE INTO completed_days "
            "SELECT date, day_type, completed_at, cycle_index FROM completed_days_old"
        )
        conn.execute("DROP TABLE completed_days_old")
        conn.commit()


def get_completed_days():
    """Return {date: primary_type} — climbing/training/flex/recovery beat presleep/rest for display."""
    conn = _connect()
    rows = conn.execute(
        "SELECT date, day_type FROM completed_days ORDER BY completed_at ASC"
    ).fetchall()
    conn.close()
    result = {}
    for date, day_type in rows:
        existing = result.get(date)
        if existing is None:
            result[date] = day_type
        elif existing.startswith("presleep") or existing == "rest":
            result[date] = day_type
    return result


def get_all_completed_today(date_key):
    """Return set of all day_types completed on date_key."""
    conn = _connect()
    rows = conn.execute(
        "SELECT day_type FROM completed_days WHERE date = ?", (date_key,)
    ).fetchall()
    conn.close()
    return {row[0] for row in rows}


def is_routine_completed(date_key, day_type):
    conn = _connect()
    row = conn.execute(
        "SELECT 1 FROM completed_days WHERE date = ? AND day_type = ?",
        (date_key, day_type),
    ).fetchone()
    conn.close()
    return row is not None


def get_next_cycle_index():
    """Return the cycle index to assign to the next completed non-climbing day."""
    from routines import CYCLE
    conn = _connect()
    row = conn.execute(
        "SELECT cycle_index FROM completed_days "
        "WHERE cycle_index IS NOT NULL "
        "ORDER BY completed_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    if row is None:
        return 0
    return (row[0] + 1) % len(CYCLE)


def get_suggested_type():
    """Return the routine type suggested for today based on the cycle."""
    from routines import CYCLE
    return CYCLE[get_next_cycle_index()]


def set_completed(date_key, day_type):
    # Add-on routines (climbing, shoulder, presleep) sit outside the cycle and
    # don't advance it — only the day types listed in CYCLE do.
    from routines import CYCLE
    cycle_index = get_next_cycle_index() if day_type in CYCLE else None
    conn = _connect()
    conn.execute(
        "INSERT OR REPLACE INTO completed_days (date, day_type, completed_at, cycle_index) "
        "VALUES (?, ?, ?, ?)",
        (date_key, day_type, datetime.now().isoformat(), cycle_index),
    )
    conn.commit()
    conn.close()


def remove_completed(date_key, day_type):
    conn = _connect()
    conn.execute(
        "DELETE FROM completed_days WHERE date = ? AND day_type = ?",
        (date_key, day_type),
    )
    conn.commit()
    conn.close()


def get_checked_exercises(date_prefix):
    conn = _connect()
    rows = conn.execute(
        "SELECT id FROM checked_exercises WHERE id LIKE ? AND checked = 1",
        (f"{date_prefix}-%",),
    ).fetchall()
    conn.close()
    return {row[0] for row in rows}


def set_session_type(date_key, day_type):
    conn = _connect()
    conn.execute(
        "INSERT OR REPLACE INTO sessions (date, day_type) VALUES (?, ?)",
        (date_key, day_type),
    )
    conn.commit()
    conn.close()


def get_session_type(date_key):
    conn = _connect()
    row = conn.execute(
        "SELECT day_type FROM sessions WHERE date = ?", (date_key,)
    ).fetchone()
    conn.close()
    return row[0] if row else None


def toggle_exercise(exercise_id):
    conn = _connect()
    row = conn.execute(
        "SELECT checked FROM checked_exercises WHERE id = ?", (exercise_id,)
    ).fetchone()
    if row:
        new_val = 0 if row[0] else 1
        conn.execute(
            "UPDATE checked_exercises SET checked = ? WHERE id = ?",
            (new_val, exercise_id),
        )
    else:
        conn.execute(
            "INSERT INTO checked_exercises (id, checked) VALUES (?, 1)",
            (exercise_id,),
        )
    conn.commit()
    conn.close()


def get_streak():
    completed = get_completed_days()
    from datetime import date, timedelta
    count = 0
    d = date.today()
    if d.isoformat() not in completed:
        d -= timedelta(days=1)
    while d.isoformat() in completed:
        count += 1
        d -= timedelta(days=1)
    return count


def get_total():
    conn = _connect()
    row = conn.execute("SELECT COUNT(DISTINCT date) FROM completed_days").fetchone()
    conn.close()
    return row[0] if row else 0


def get_year_data(year):
    """Return {date: primary_type} for the calendar — same priority as get_completed_days."""
    conn = _connect()
    rows = conn.execute(
        "SELECT date, day_type FROM completed_days WHERE date LIKE ? ORDER BY completed_at ASC",
        (f"{year}-%",),
    ).fetchall()
    conn.close()
    result = {}
    for d, day_type in rows:
        existing = result.get(d)
        if existing is None:
            result[d] = day_type
        elif existing.startswith("presleep") or existing == "rest":
            result[d] = day_type
    return result


def get_best_streak():
    from datetime import date
    completed = get_completed_days()
    if not completed:
        return 0
    dates = sorted(completed.keys())
    best = current = 1
    for i in range(1, len(dates)):
        d1 = date.fromisoformat(dates[i - 1])
        d2 = date.fromisoformat(dates[i])
        if (d2 - d1).days == 1:
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


def get_type_counts():
    conn = _connect()
    rows = conn.execute(
        "SELECT day_type, COUNT(*) FROM completed_days GROUP BY day_type"
    ).fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}


def upsert_exercise_log(date_key, day_type, exercise_name, flagged=None, effort=None, note=None):
    """Create or update a log entry for one exercise. Only provided fields are changed."""
    conn = _connect()
    row = conn.execute(
        "SELECT flagged, effort, note FROM exercise_logs WHERE date=? AND day_type=? AND exercise_name=?",
        (date_key, day_type, exercise_name),
    ).fetchone()
    if row:
        new_flagged = flagged if flagged is not None else row[0]
        new_effort  = effort  if effort  is not None else row[1]
        new_note    = note    if note    is not None else row[2]
        conn.execute(
            "UPDATE exercise_logs SET flagged=?, effort=?, note=?, logged_at=? "
            "WHERE date=? AND day_type=? AND exercise_name=?",
            (new_flagged, new_effort, new_note, datetime.now().isoformat(),
             date_key, day_type, exercise_name),
        )
    else:
        conn.execute(
            "INSERT INTO exercise_logs (date, day_type, exercise_name, flagged, effort, note, logged_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (date_key, day_type, exercise_name,
             flagged or 0, effort, note, datetime.now().isoformat()),
        )
    conn.commit()
    conn.close()


def get_exercise_log(date_key, day_type, exercise_name):
    """Return {flagged, effort, note} for one exercise, or None."""
    conn = _connect()
    row = conn.execute(
        "SELECT flagged, effort, note FROM exercise_logs WHERE date=? AND day_type=? AND exercise_name=?",
        (date_key, day_type, exercise_name),
    ).fetchone()
    conn.close()
    if row:
        return {"flagged": bool(row[0]), "effort": row[1], "note": row[2]}
    return None


def get_exercise_history(exercise_name, limit=30):
    """Return last N log rows for an exercise, newest first."""
    conn = _connect()
    rows = conn.execute(
        "SELECT date, day_type, flagged, effort, note FROM exercise_logs "
        "WHERE exercise_name=? ORDER BY date DESC, logged_at DESC LIMIT ?",
        (exercise_name, limit),
    ).fetchall()
    conn.close()
    return [{"date": r[0], "day_type": r[1], "flagged": bool(r[2]),
             "effort": r[3], "note": r[4]} for r in rows]


def get_flagged_exercises(limit=50):
    """Return recent flagged exercise entries, newest first."""
    conn = _connect()
    rows = conn.execute(
        "SELECT date, day_type, exercise_name, effort, note FROM exercise_logs "
        "WHERE flagged=1 ORDER BY date DESC, logged_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [{"date": r[0], "day_type": r[1], "exercise_name": r[2],
             "effort": r[3], "note": r[4]} for r in rows]


def get_logs_for_session(date_key, day_type):
    """Return all log entries for a session keyed by exercise_name."""
    conn = _connect()
    rows = conn.execute(
        "SELECT exercise_name, flagged, effort, note FROM exercise_logs "
        "WHERE date=? AND day_type=?",
        (date_key, day_type),
    ).fetchall()
    conn.close()
    return {r[0]: {"flagged": bool(r[1]), "effort": r[2], "note": r[3]} for r in rows}


def clear_all():
    conn = _connect()
    conn.execute("DELETE FROM completed_days")
    conn.execute("DELETE FROM checked_exercises")
    conn.execute("DELETE FROM exercise_logs")
    conn.commit()
    conn.close()
