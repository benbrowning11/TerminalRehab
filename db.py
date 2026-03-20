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
            date TEXT PRIMARY KEY,
            day_type TEXT NOT NULL,
            completed_at TEXT NOT NULL,
            cycle_index INTEGER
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
    conn.commit()
    return conn


def get_completed_days():
    conn = _connect()
    rows = conn.execute("SELECT date, day_type FROM completed_days").fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}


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
    # Climbing and presleep variants don't advance the cycle
    cycle_index = None if day_type == "climbing" or day_type.startswith("presleep") else get_next_cycle_index()
    conn = _connect()
    conn.execute(
        "INSERT OR REPLACE INTO completed_days (date, day_type, completed_at, cycle_index) "
        "VALUES (?, ?, ?, ?)",
        (date_key, day_type, datetime.now().isoformat(), cycle_index),
    )
    conn.commit()
    conn.close()


def remove_completed(date_key):
    conn = _connect()
    conn.execute("DELETE FROM completed_days WHERE date = ?", (date_key,))
    conn.execute("DELETE FROM checked_exercises WHERE id LIKE ?", (f"{date_key}-%",))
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
    return len(get_completed_days())


def get_year_data(year):
    conn = _connect()
    rows = conn.execute(
        "SELECT date, day_type FROM completed_days WHERE date LIKE ?",
        (f"{year}-%",),
    ).fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}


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


def clear_all():
    conn = _connect()
    conn.execute("DELETE FROM completed_days")
    conn.execute("DELETE FROM checked_exercises")
    conn.commit()
    conn.close()
