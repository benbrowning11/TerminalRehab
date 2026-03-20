#!/usr/bin/env python3
"""
TerminalRehab — climbing prehab & strength tracker
A keyboard-driven TUI for Omarchy / Hyprland
"""

import subprocess
from datetime import date, timedelta
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll, Horizontal
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from textual.reactive import reactive
from rich.text import Text

import db
from routines import ROUTINES, CYCLE, DAY_ORDER, REST_INFO, CYCLE_LABELS, PRESLEEP_TYPES
from exercise_how import HOW_TO

# ── Helpers ──────────────────────────────────────────────────

def today_key():
    from datetime import datetime, timedelta
    now = datetime.now()
    # Before 4am counts as still the previous day
    if now.hour < 4:
        return (date.today() - timedelta(days=1)).isoformat()
    return date.today().isoformat()

def day_color(day_type):
    if day_type == "rest":
        return REST_INFO["color"]
    if day_type and day_type in ROUTINES:
        return ROUTINES[day_type]["color"]
    return "#333333"


# ── Stats / Calendar Screen ───────────────────────────────────

class StatsScreen(Screen):
    BINDINGS = [
        Binding("h", "prev_year", "← Year"),
        Binding("l", "next_year", "Year →"),
    ]

    year = reactive(date.today().year)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(
            Static(id="stats-summary"),
            Static(id="cal-display"),
            Static(id="cal-legend"),
            Static(id="cal-monthly"),
            can_focus=False,
        )
        yield Footer()

    def on_mount(self):
        self.refresh_all()

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()

    def watch_year(self, value):
        self.refresh_all()

    def action_prev_year(self):
        self.year -= 1

    def action_next_year(self):
        self.year += 1

    def refresh_all(self):
        self._refresh_stats()
        self._refresh_calendar()

    def _refresh_stats(self):
        streak = db.get_streak()
        best = db.get_best_streak()
        total = db.get_total()
        today = date.today()
        counts = db.get_type_counts()

        this_year = sum(
            1 for d in db.get_completed_days()
            if d.startswith(str(today.year))
        )
        this_month = sum(
            1 for d in db.get_completed_days()
            if d.startswith(today.strftime("%Y-%m"))
        )

        t = Text("\n")
        t.append("  STATS\n", style="bold")
        t.append("  ─────────────────────────────────────────\n", style="dim")
        t.append("  Streak   ", style="dim")
        t.append(f"{streak}", style="bold green" if streak > 0 else "bold")
        t.append(" days   Best  ", style="dim")
        t.append(f"{best}", style="bold #c4895a")
        t.append(" days\n", style="dim")
        t.append("  Total    ", style="dim")
        t.append(f"{total}", style="bold")
        t.append("        This year  ", style="dim")
        t.append(f"{this_year}", style="bold")
        t.append("   This month  ", style="dim")
        t.append(f"{this_month}", style="bold")
        t.append("\n\n  BY TYPE\n", style="dim")

        all_types = [(k, ROUTINES[k]) for k in DAY_ORDER] + [("rest", REST_INFO)]
        for key, info in all_types:
            count = counts.get(key, 0)
            t.append(f"  {info['icon']} {info['label']:<22}", style=info["color"])
            t.append(f"{count}\n", style="bold" if count > 0 else "dim")

        t.append("\n")
        self.query_one("#stats-summary").update(t)

    def _refresh_calendar(self):
        year_data = db.get_year_data(self.year)
        today_str = today_key()

        months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        grid = Text()
        grid.append(f"  ◂  {self.year}  ▸  ", style="bold")
        grid.append("(h/l)\n\n", style="dim")

        d = date(self.year, 1, 1)
        while d.weekday() != 0:
            d -= timedelta(days=1)

        end = date(self.year, 12, 31)
        weeks = []
        while d <= end or len(weeks) < 52:
            week = [d + timedelta(days=i) for i in range(7)]
            d = week[-1] + timedelta(days=1)
            weeks.append(week)
            if weeks[-1][-1] > end and len(weeks) >= 52:
                break

        for row_idx, label in enumerate(["Mo","Tu","We","Th","Fr","Sa","Su"]):
            grid.append(f"  {label} ", style="dim")
            for week in weeks:
                day = week[row_idx]
                dk = day.isoformat()
                if day.year != self.year:
                    grid.append("  ")
                elif dk in year_data:
                    color = day_color(year_data[dk])
                    style = f"bold {color} underline" if dk == today_str else color
                    grid.append("██", style=style)
                elif dk == today_str:
                    grid.append("▒▒", style="bold white")
                elif day > date.today():
                    grid.append("░░", style="#333333")
                else:
                    grid.append("░░", style="#1e2128")
            grid.append("\n")

        self.query_one("#cal-display").update(grid)

        legend = Text("\n  ")
        legend.append("░░", style="#1e2128")
        legend.append(" Empty  ")
        for key in DAY_ORDER:
            r = ROUTINES[key]
            legend.append("██", style=r["color"])
            legend.append(f" {r['label']}  ")
        legend.append("██", style=REST_INFO["color"])
        legend.append(f" {REST_INFO['label']}  ")
        legend.append("▒▒", style="white")
        legend.append(" Today")
        self.query_one("#cal-legend").update(legend)

        monthly = Text("\n")
        for mi, m in enumerate(months):
            count = sum(1 for dk in year_data if dk.startswith(f"{self.year}-{mi+1:02d}"))
            style = "bold green" if count > 0 else "dim"
            monthly.append(f"  {m}: ", style="dim")
            monthly.append(f"{count}", style=style)
            if (mi + 1) % 4 == 0:
                monthly.append("\n")
        monthly.append("\n")
        self.query_one("#cal-monthly").update(monthly)


# ── Cycle Screen ──────────────────────────────────────────────

class CycleScreen(Screen):

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="cycle-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_cycle()

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()
        elif event.key in ("enter", "space"):
            suggested = db.get_suggested_type()
            if suggested in ROUTINES:
                self.app.push_screen(RoutineScreen(suggested))

    def refresh_cycle(self):
        next_idx = db.get_next_cycle_index()
        completed = db.get_completed_days()
        today = today_key()

        text = Text("\n")
        text.append("  ROUTINE CYCLE\n", style="bold")
        text.append("  Climbing inserts freely — the cycle only advances on other days.\n\n", style="dim")

        for i, key in enumerate(CYCLE):
            is_next = i == next_idx
            label = CYCLE_LABELS[key]
            if key in ROUTINES:
                color = ROUTINES[key]["color"]
                icon = ROUTINES[key]["icon"]
            else:
                color = REST_INFO["color"]
                icon = REST_INFO["icon"]

            if is_next:
                text.append(f"  ▸ [{i+1}] ", style=f"bold {color}")
                text.append(f"{icon} {label}", style=f"bold {color}")
                text.append("  ← next up", style="bold yellow")
            else:
                text.append(f"    [{i+1}] ", style="dim")
                text.append(f"{icon} {label}", style="dim")
            text.append("\n")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  LAST 7 DAYS\n  ", style="dim")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            dk = d.isoformat()
            if dk in completed:
                text.append("██", style=day_color(completed[dk]))
            elif dk == today:
                text.append("▒▒", style="white")
            else:
                text.append("░░", style="#1e2128")
            text.append(" ")
        text.append("\n  ")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            text.append(f"{d.strftime('%a')[:2]} ", style="dim")
        text.append("\n\n  [escape / q] back\n\n", style="dim")

        self.query_one("#cycle-display").update(text)


# ── Exercise Info Screen ─────────────────────────────────────

class InfoScreen(Screen):

    def __init__(self, exercise):
        super().__init__()
        self.exercise = exercise

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="info-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        ex = self.exercise
        text = Text("\n")
        text.append(f"  {ex['name']}\n", style="bold")
        if ex.get("sets"):
            text.append(f"  {ex['sets']}\n", style="bold #c4895a")
        text.append("\n")

        text.append("  HOW TO DO IT\n", style="bold white")
        text.append("  ─────────────────────────────────────────\n", style="#555555")
        how = HOW_TO.get(ex["name"], ex.get("detail", "No instructions available yet."))
        for line in how.splitlines():
            text.append(f"  {line}\n", style="")
        text.append("\n")

        text.append("  WHY THIS MATTERS\n", style="bold #c4895a")
        text.append("  ─────────────────────────────────────────\n", style="#c4895a")
        text.append(f"  {ex.get('why', '')}\n\n")
        text.append("  [escape / q] back\n\n", style="dim")
        self.query_one("#info-display").update(text)

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()


# ── Routine Screen ────────────────────────────────────────────

class RoutineScreen(Screen):
    BINDINGS = [
        Binding("space", "toggle_check", "Check"),
        Binding("i", "show_info", "How & Why"),
        Binding("d", "mark_done", "Complete Day"),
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
        bonus_separator_added = False
        for si, section in enumerate(self.routine["sections"]):
            is_bonus = section.get("bonus", False)
            if is_bonus and not bonus_separator_added:
                self.flat_items.append({"type": "bonus_separator"})
                bonus_separator_added = True
            self.flat_items.append({"type": "header", "section": section})
            for ei, ex in enumerate(section["exercises"]):
                self.flat_items.append({
                    "type": "exercise",
                    "exercise": ex,
                    "id": f"{self.date_key}-{si}-{ei}",
                    "bonus": is_bonus,
                })

    def _non_selectable(self, item):
        return item["type"] in ("header", "bonus_separator")

    def compose(self) -> ComposeResult:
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

    def action_show_info(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if item and item["type"] == "exercise":
            self.app.push_screen(InfoScreen(item["exercise"]))

    def action_mark_done(self):
        completed = db.get_completed_days()
        if self.date_key in completed:
            db.remove_completed(self.date_key)  # toggle off for today only
        else:
            db.set_completed(self.date_key, self.day_type)
        self.refresh_display()

    def refresh_display(self):
        checked = db.get_checked_exercises(self.date_key)
        completed = db.get_completed_days()
        is_done = self.date_key in completed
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
                if ex.get("sets"):
                    text.append(f"  {ex['sets']}", style=color)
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
        else:
            panel.append("  Select an exercise\n", style="dim")
            panel.append("  to see instructions.\n", style="dim")
        self.query_one("#routine-info").update(panel)


# ── Pre-Sleep Menu ───────────────────────────────────────────

class PreSleepMenuScreen(Screen):
    BINDINGS = [
        Binding("j", "cursor_down", show=False),
        Binding("k", "cursor_up", show=False),
        Binding("down", "cursor_down", show=False),
        Binding("up", "cursor_up", show=False),
        Binding("enter", "select", "Open"),
        Binding("escape", "dismiss", "Back"),
    ]

    cursor = reactive(0)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="presleep-menu"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_display()

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()

    def watch_cursor(self, _):
        self.refresh_display()

    def action_cursor_up(self):
        self.cursor = max(0, self.cursor - 1)

    def action_cursor_down(self):
        self.cursor = min(len(PRESLEEP_TYPES) - 1, self.cursor + 1)

    def action_select(self):
        key = PRESLEEP_TYPES[self.cursor]
        self.app.pop_screen()
        self.app.push_screen(RoutineScreen(key))

    def action_dismiss(self):
        self.app.pop_screen()

    def refresh_display(self):
        text = Text("\n")
        text.append("  🌙 PRE-SLEEP STRETCHING\n", style="bold #7a8bb8")
        text.append("  Choose your focus for tonight:\n\n", style="dim")
        text.append("  ─────────────────────────────────────────\n", style="dim")

        for i, key in enumerate(PRESLEEP_TYPES):
            r = ROUTINES[key]
            is_cursor = i == self.cursor
            prefix = "\n ▸ " if is_cursor else "\n   "
            name_style = f"bold reverse" if is_cursor else "bold"
            text.append(prefix)
            text.append(f"{r['label']}", style=name_style)
            text.append(f"\n     {r['subtitle']}\n", style="dim")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  [j/k] navigate   [enter] open   [escape] back\n\n", style="dim")
        self.query_one("#presleep-menu").update(text)


# ── Resume Screen ────────────────────────────────────────────

class ResumeScreen(Screen):
    BINDINGS = [
        Binding("r", "resume", "Resume"),
        Binding("escape", "dismiss", "Dismiss"),
    ]

    def __init__(self, day_type, checked_count, total_count):
        super().__init__()
        self.day_type = day_type
        self.checked_count = checked_count
        self.total_count = total_count

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="resume-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        r = ROUTINES[self.day_type]
        color = r["color"]
        bar_width = 28
        filled = int((self.checked_count / self.total_count) * bar_width) if self.total_count else 0

        text = Text("\n")
        text.append("  SESSION IN PROGRESS\n", style="bold yellow")
        text.append("  ─────────────────────────────────────────\n\n", style="dim")
        text.append(f"  {r['icon']} {r['label']}\n", style=f"bold {color}")
        text.append(f"  {r['subtitle']}\n\n", style="dim")
        text.append("  ")
        text.append("█" * filled, style=color)
        text.append("░" * (bar_width - filled), style="#333333")
        text.append(f"  {self.checked_count}/{self.total_count} exercises\n\n", style="dim")
        text.append("  [r] Resume   [escape] Dismiss\n\n", style="dim")
        self.query_one("#resume-display").update(text)

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.action_dismiss()

    def action_resume(self):
        self.app.pop_screen()
        self.app.push_screen(RoutineScreen(self.day_type))

    def action_dismiss(self):
        self.app.pop_screen()


# ── Main Screen ──────────────────────────────────────────────

class MainScreen(Screen):
    BINDINGS = [
        Binding("1", "open_climbing", "Climbing"),
        Binding("2", "open_training_a", "Training A"),
        Binding("3", "open_training_b", "Training B"),
        Binding("4", "open_flex", "Flex"),
        Binding("5", "open_recovery", "Recovery"),
        Binding("n", "open_presleep", "Pre-Sleep"),
        Binding("r", "log_rest", "Rest"),
        Binding("c", "open_cycle", "Cycle"),
        Binding("s", "open_stats", "Stats"),
        Binding("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="main-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_main()
        self._check_resume()

    def _check_resume(self):
        today = today_key()
        session_type = db.get_session_type(today)
        if not session_type or session_type not in ROUTINES:
            return
        checked = db.get_checked_exercises(today)
        if not checked:
            return
        completed = db.get_completed_days()
        if today in completed:
            return
        r = ROUTINES[session_type]
        total = sum(len(s["exercises"]) for s in r["sections"] if not s.get("bonus", False))
        self.app.push_screen(ResumeScreen(session_type, len(checked), total))

    def on_screen_resume(self):
        self.refresh_main()

    def on_key(self, event) -> None:
        match event.key:
            case "1": self.action_open_climbing()
            case "2": self.action_open_training_a()
            case "3": self.action_open_training_b()
            case "4": self.action_open_flex()
            case "5": self.action_open_recovery()
            case "n": self.action_open_presleep()
            case "r": self.action_log_rest()
            case "c": self.action_open_cycle()
            case "s": self.action_open_stats()
            case "q": self.app.exit()

    def refresh_main(self):
        streak = db.get_streak()
        total = db.get_total()
        completed = db.get_completed_days()
        today = today_key()
        today_type = completed.get(today)
        suggested_type = db.get_suggested_type()

        text = Text("\n")
        text.append("  STREAK ", style="dim")
        text.append(f"{streak}", style="bold green" if streak > 0 else "dim")
        text.append("   TOTAL ", style="dim")
        text.append(f"{total}", style="bold #c4895a")
        text.append("\n\n")

        text.append(f"  {date.today().strftime('%A, %d %B %Y')}\n", style="bold")
        if today_type:
            if today_type == "rest":
                text.append(f"  ✓ Completed: {REST_INFO['icon']} {REST_INFO['label']}\n\n", style="green")
            else:
                r = ROUTINES[today_type]
                text.append(f"  ✓ Completed: {r['icon']} {r['label']}\n\n", style="green")
        elif suggested_type == "rest":
            text.append(f"  Suggested: {REST_INFO['icon']} {REST_INFO['label']}", style=REST_INFO["color"])
            text.append("  [r] to log\n\n", style="dim italic")
        else:
            r = ROUTINES[suggested_type]
            text.append(f"  Suggested: {r['icon']} {r['label']}", style=r["color"])
            text.append(f"  [{DAY_ORDER.index(suggested_type) + 1}] to open\n\n", style="dim italic")

        text.append("  ─────────────────────────────────────────\n", style="dim")
        text.append("  Choose your day:\n\n", style="bold")

        for i, key in enumerate([k for k in DAY_ORDER if k != "presleep"], 1):
            r = ROUTINES[key]
            is_done = today_type == key
            is_suggested = suggested_type == key
            text.append(f"  [{i}] ", style=f"bold {r['color']}")
            text.append(f"{r['icon']} {r['label']}", style="bold green" if is_done else "bold")
            text.append(f"  {r['subtitle']}", style="dim")
            if is_done:
                text.append("  ✓", style="green")
            elif is_suggested:
                text.append("  ←", style=r["color"])
            text.append("\n")

        is_rest_done = today_type == "rest"
        is_rest_suggested = suggested_type == "rest"
        text.append(f"  [r] ", style=f"bold {REST_INFO['color']}")
        text.append(f"{REST_INFO['icon']} {REST_INFO['label']}", style="bold green" if is_rest_done else "bold")
        if is_rest_done:
            text.append("  ✓", style="green")
        elif is_rest_suggested:
            text.append("  ←", style=REST_INFO["color"])
        text.append("\n")

        is_ps_done = today_type in PRESLEEP_TYPES
        text.append(f"\n  [n] ", style="bold #7a8bb8")
        text.append("🌙 Pre-Sleep Stretch", style="bold green" if is_ps_done else "bold")
        if is_ps_done:
            text.append(f"  ✓ {ROUTINES[today_type]['label']}", style="green")
        else:
            text.append("  General · Splits · Upper Body", style="dim")
        text.append("\n")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  [c] Cycle   [s] Stats   [q] Quit\n\n", style="dim")

        text.append("  LAST 7 DAYS\n  ", style="dim")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            dk = d.isoformat()
            if dk in completed:
                text.append("██", style=day_color(completed[dk]))
            else:
                text.append("░░", style="#1e2128")
            text.append(" ")
        text.append("\n  ")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            text.append(f"{d.strftime('%a')[:2]} ", style="dim")
        text.append("\n\n")

        self.query_one("#main-display").update(text)

    def action_open_climbing(self):
        self.app.push_screen(RoutineScreen("climbing"))

    def action_open_training_a(self):
        self.app.push_screen(RoutineScreen("training_a"))

    def action_open_training_b(self):
        self.app.push_screen(RoutineScreen("training_b"))

    def action_open_flex(self):
        self.app.push_screen(RoutineScreen("flex"))

    def action_open_recovery(self):
        self.app.push_screen(RoutineScreen("recovery"))

    def action_open_presleep(self):
        self.app.push_screen(PreSleepMenuScreen())

    def action_log_rest(self):
        completed = db.get_completed_days()
        today = today_key()
        if today in completed and completed[today] == "rest":
            db.remove_completed(today)
        else:
            db.set_completed(today, "rest")
        self.refresh_main()

    def action_open_cycle(self):
        self.app.push_screen(CycleScreen())

    def action_open_stats(self):
        self.app.push_screen(StatsScreen())


# ── App ──────────────────────────────────────────────────────

class TerminalRehab(App):
    TITLE = "TerminalRehab"
    SUB_TITLE = "climbing prehab & strength"
    CSS = """
    Screen {
        background: #0f1115;
    }
    Header {
        background: #181b21;
        color: #c4895a;
    }
    Footer {
        background: #181b21;
    }
    VerticalScroll {
        background: #0f1115;
    }
    Static {
        background: #0f1115;
    }
    #routine-body {
        height: 1fr;
        width: 100%;
    }
    #routine-left {
        width: 1fr;
        height: 100%;
        background: #0f1115;
    }
    #routine-right {
        width: 44;
        height: 100%;
        background: #0d0f13;
        border-left: solid #1e2128;
        display: none;
    }
    """

    def on_mount(self):
        self.push_screen(MainScreen())


def main():
    import traceback
    from pathlib import Path
    try:
        app = TerminalRehab()
        app.run()
    except Exception:
        log_path = Path.home() / ".local" / "share" / "terminalrehab" / "crash.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a") as f:
            from datetime import datetime
            f.write(f"\n--- {datetime.now().isoformat()} ---\n")
            traceback.print_exc(file=f)
        print(f"TerminalRehab crashed. Log saved to {log_path}")
        raise


if __name__ == "__main__":
    main()
