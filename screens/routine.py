import subprocess

from textual.binding import Binding
from textual.containers import VerticalScroll, Horizontal
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from textual.reactive import reactive
from rich.text import Text

import db
import settings
from routines import ROUTINES, BONUS_SECTIONS, exercise_sets_display
from exercise_how import HOW_TO
from helpers import today_key
from screens.info import InfoScreen
from screens.timer import TimerScreen, exercise_timer_phases


class RoutineScreen(Screen):
    BINDINGS = [
        Binding("space", "toggle_check", "Check"),
        Binding("t", "start_timer", "Timer"),
        Binding("i", "show_info", "How & Why"),
        Binding("d", "mark_done", "Complete"),
        Binding("f", "flag_exercise", "Flag pain"),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("j", "cursor_down", "Down", show=False),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
    ]

    cursor = reactive(0)
    _elapsed = reactive(0)

    def __init__(self, day_type):
        super().__init__()
        self.day_type = day_type
        self.routine = ROUTINES[day_type]
        self.date_key = today_key()
        self.flat_items = []

        # Core sections
        for si, section in enumerate(self.routine["sections"]):
            self.flat_items.append({"type": "header", "section": section})
            for ei, ex in enumerate(section["exercises"]):
                self.flat_items.append({
                    "type": "exercise",
                    "exercise": ex,
                    "id": f"{self.date_key}-{self.day_type}-{si}-{ei}",
                    "bonus": False,
                })

        # Bonus sections (looked up from BONUS_SECTIONS by key)
        bonus_keys = self.routine.get("bonus", [])
        if bonus_keys:
            self.flat_items.append({"type": "bonus_separator"})
            for bi, key in enumerate(bonus_keys):
                section = BONUS_SECTIONS[key]
                self.flat_items.append({"type": "header", "section": section})
                for ei, ex in enumerate(section["exercises"]):
                    self.flat_items.append({
                        "type": "exercise",
                        "exercise": ex,
                        "id": f"{self.date_key}-{self.day_type}-b{bi}-{ei}",
                        "bonus": True,
                    })

    def _non_selectable(self, item):
        return item["type"] in ("header", "bonus_separator")

    def compose(self):
        yield Header(show_clock=False)
        with Horizontal(id="routine-body"):
            yield VerticalScroll(Static(id="routine-display"), can_focus=False, id="routine-left")
            yield VerticalScroll(Static(id="routine-info"), can_focus=False, id="routine-right")
        yield Footer()

    def on_mount(self):
        while self.cursor < len(self.flat_items) and self._non_selectable(self.flat_items[self.cursor]):
            self.cursor += 1
        self.refresh_display()
        db.set_session_type(self.date_key, self.day_type)
        self.set_interval(1.0, self._tick_timer)
        try:
            self._inhibit_proc = subprocess.Popen(
                ["systemd-inhibit", "--what=idle:sleep", "--who=Send",
                 "--why=Exercise in progress", "--mode=block", "sleep", "infinity"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except Exception:
            self._inhibit_proc = None

    def _tick_timer(self):
        self._elapsed += 1
        self.refresh_display()

    def on_unmount(self):
        if getattr(self, "_inhibit_proc", None):
            self._inhibit_proc.terminate()

    def on_resize(self):
        self.query_one("#routine-right").display = self.size.width >= 100

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()
        elif event.key in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0"):
            self._set_effort(10 if event.key == "0" else int(event.key))

    def _set_effort(self, effort):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if item and item["type"] == "exercise":
            db.upsert_exercise_log(self.date_key, self.day_type, item["exercise"]["name"], effort=effort)
            self.refresh_display()

    def action_flag_exercise(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if item and item["type"] == "exercise":
            ex = item["exercise"]
            log = db.get_exercise_log(self.date_key, self.day_type, ex["name"])
            currently_flagged = log["flagged"] if log else False
            db.upsert_exercise_log(self.date_key, self.day_type, ex["name"], flagged=not currently_flagged)
            self.refresh_display()

    def action_cursor_up(self):
        new = self.cursor - 1
        while new >= 0 and self._non_selectable(self.flat_items[new]):
            new -= 1
        if new >= 0:
            self.cursor = new
        self.refresh_display()

    def action_cursor_down(self):
        new = self.cursor + 1
        while new < len(self.flat_items) and self._non_selectable(self.flat_items[new]):
            new += 1
        if new < len(self.flat_items):
            self.cursor = new
        self.refresh_display()

    def action_toggle_check(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if item and item["type"] == "exercise":
            was_checked = item["id"] in db.get_checked_exercises(self.date_key)
            db.toggle_exercise(item["id"])
            if not was_checked:
                self.action_cursor_down()  # auto-advance only when checking

    def action_start_timer(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if not item or item["type"] != "exercise":
            return
        ex = item["exercise"]
        phases = exercise_timer_phases(ex)
        if not phases:
            return

        def on_timer_done(result):
            if not result:
                self.refresh_display()
                return
            completed = result.get("completed", False)
            effort = result.get("effort")
            flagged = result.get("flagged", False)
            if effort is not None or flagged:
                db.upsert_exercise_log(
                    self.date_key, self.day_type, ex["name"],
                    effort=effort,
                    flagged=flagged if flagged else None,
                )
            if completed:
                already_checked = item["id"] in db.get_checked_exercises(self.date_key)
                if not already_checked:
                    db.toggle_exercise(item["id"])
                    self.action_cursor_down()
                    return
            self.refresh_display()

        s = settings.load()
        pot = s.get("prompt_on_timer", {})
        show_difficulty = pot.get("enabled", True) and pot.get(self.day_type, True)
        self.app.push_screen(TimerScreen(ex, phases, show_difficulty=show_difficulty), on_timer_done)

    def action_show_info(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if item and item["type"] == "exercise":
            self.app.push_screen(InfoScreen(item["exercise"]))

    def action_mark_done(self):
        if db.is_routine_completed(self.date_key, self.day_type):
            db.remove_completed(self.date_key, self.day_type)
            self.refresh_display()
        else:
            s = settings.load()
            poc = s.get("prompt_on_completion", {})
            show_review = poc.get("enabled", True) and poc.get(self.day_type, True)

            if not show_review:
                db.set_completed(self.date_key, self.day_type)
                self.refresh_display()
                return

            checked = db.get_checked_exercises(self.date_key)
            completed_exercises = [
                item["exercise"] for item in self.flat_items
                if item["type"] == "exercise" and item["id"] in checked
            ]
            def on_review_done(confirmed: bool):
                if confirmed:
                    db.set_completed(self.date_key, self.day_type)
                self.refresh_display()
            from screens.review import ReviewScreen
            self.app.push_screen(ReviewScreen(self.day_type, self.date_key, completed_exercises), on_review_done)

    def refresh_display(self):
        checked = db.get_checked_exercises(self.date_key)
        logs = db.get_logs_for_session(self.date_key, self.day_type)
        is_done = db.is_routine_completed(self.date_key, self.day_type)
        r = self.routine
        color = r["color"]

        core_items = [i for i in self.flat_items if i["type"] == "exercise" and not i.get("bonus")]
        bonus_items = [i for i in self.flat_items if i["type"] == "exercise" and i.get("bonus")]
        core_checked = sum(1 for i in core_items if i["id"] in checked)
        bonus_checked = sum(1 for i in bonus_items if i["id"] in checked)
        total_core = len(core_items)
        total_bonus = len(bonus_items)

        mins, secs = divmod(self._elapsed, 60)
        hrs, mins = divmod(mins, 60)
        timer_str = f"{hrs}:{mins:02d}:{secs:02d}" if hrs else f"{mins:02d}:{secs:02d}"

        text = Text("\n")
        text.append(f"  {r['icon']} {r['label']}", style=f"bold {color}")
        if is_done:
            text.append("  ✓ COMPLETED", style="bold green")
        text.append(f"  ⏱ {timer_str}", style="dim")
        text.append(f"\n  {r['subtitle']}\n", style="dim")

        bar_width = 28
        filled = int((core_checked / total_core) * bar_width) if total_core > 0 else 0
        bar_color = "green" if core_checked == total_core else color
        text.append("  core  ")
        text.append("█" * filled, style=bar_color)
        text.append("░" * (bar_width - filled), style="#333333")
        text.append(f" {core_checked}/{total_core}", style="dim")
        if total_bonus > 0:
            text.append("   bonus ", style="dim")
            text.append(f"{bonus_checked}/{total_bonus}", style="dim" if bonus_checked == 0 else "#7a7a7a")
        text.append("\n\n")

        for idx, item in enumerate(self.flat_items):
            is_cursor = idx == self.cursor

            if item["type"] == "bonus_separator":
                text.append("\n  ── BONUS ", style="bold #6a6a6a")
                text.append("optional — do when you have time", style="dim")
                text.append(" ──\n", style="bold #6a6a6a")

            elif item["type"] == "header":
                section = item["section"]
                text.append(f"\n  ── {section['title']} ", style=f"bold {color}")
                text.append(f"({section['time']})", style="dim")
                text.append(" ──\n", style=f"bold {color}")

            else:
                ex = item["exercise"]
                ex_checked = item["id"] in checked
                prefix = " ▸ " if is_cursor else "   "
                check = "✓" if ex_checked else "○"
                check_style = "green" if ex_checked else "dim"
                name_style = "strike dim" if ex_checked else ("bold reverse" if is_cursor else "bold")

                text.append(prefix)
                text.append(f"[{check}] ", style=check_style)
                text.append(f"{ex['name']}", style=name_style)
                sets_str = exercise_sets_display(ex)
                if sets_str:
                    text.append(f"  {sets_str}", style=color)
                log = logs.get(ex["name"])
                if log:
                    if log.get("effort"):
                        text.append(f"  {log['effort']}/10", style="#555555")
                    if log.get("flagged"):
                        text.append("  ⚑", style="bold red")
                text.append("\n")
                if is_cursor:
                    text.append(f"       {ex['detail']}\n", style="dim italic")

        text.append("\n")
        if is_done:
            text.append("  ✓ Day complete\n\n", style="bold green")
        else:
            text.append("  [d] Mark day complete", style="bold green")
            text.append("   [i] Why this exercise?\n\n", style="dim")

        self.query_one("#routine-display").update(text)
        self.refresh_info_panel()

    def refresh_info_panel(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        color = self.routine["color"]
        panel = Text("\n")
        if item and item["type"] == "exercise":
            ex = item["exercise"]
            panel.append(f"  {ex['name']}\n", style="bold")
            if ex.get("sets"):
                panel.append(f"  {ex['sets']}\n", style=f"bold {color}")
            panel.append("\n")
            panel.append("  HOW TO\n", style="bold white")
            panel.append("  " + "─" * 36 + "\n", style="#444444")
            how = HOW_TO.get(ex["name"], ex.get("detail", ""))
            for line in how.splitlines():
                panel.append(f"  {line}\n")
            panel.append("\n")
            panel.append("  WHY\n", style=f"bold {color}")
            panel.append("  " + "─" * 36 + "\n", style="#444444")
            panel.append(f"  {ex.get('why', '')}\n")
            panel.append("\n")
            panel.append("  LOG\n", style="bold white")
            panel.append("  " + "─" * 36 + "\n", style="#444444")
            log = db.get_exercise_log(self.date_key, self.day_type, ex["name"])
            if log and (log.get("effort") or log.get("flagged")):
                if log.get("effort"):
                    panel.append(f"  Effort: {log['effort']}/10\n")
                if log.get("flagged"):
                    panel.append("  ⚑ Pain flagged\n", style="bold red")
            else:
                panel.append("  Not yet rated\n", style="dim")
            panel.append("  [f] flag   [1-9/0=10] effort\n", style="dim")
        else:
            panel.append("  Select an exercise\n", style="dim")
            panel.append("  to see instructions.\n", style="dim")
        self.query_one("#routine-info").update(panel)
