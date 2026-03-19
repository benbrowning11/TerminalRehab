#!/usr/bin/env python3
"""
SEND IT — climbing prehab & strength tracker
A keyboard-driven TUI for Omarchy / Hyprland
"""

from datetime import date, timedelta
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from textual.reactive import reactive
from rich.text import Text

import db
from routines import ROUTINES, CYCLE, DAY_ORDER, REST_INFO, CYCLE_LABELS

# ── Helpers ──────────────────────────────────────────────────

def today_key():
    return date.today().isoformat()

def day_color(day_type):
    if day_type == "rest":
        return REST_INFO["color"]
    if day_type and day_type in ROUTINES:
        return ROUTINES[day_type]["color"]
    return "#333333"


# ── Calendar Screen ──────────────────────────────────────────

class CalendarScreen(Screen):
    BINDINGS = [
        Binding("escape", "pop_screen", "Back"),
        Binding("h", "prev_year", "← Year"),
        Binding("l", "next_year", "Year →"),
    ]

    year = reactive(date.today().year)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(
            Static(id="cal-display"),
            Static(id="cal-legend"),
            Static(id="cal-monthly"),
        )
        yield Footer()

    def on_mount(self):
        self.refresh_calendar()

    def watch_year(self, value):
        self.refresh_calendar()

    def action_prev_year(self):
        self.year -= 1

    def action_next_year(self):
        self.year += 1

    def refresh_calendar(self):
        year_data = db.get_year_data(self.year)
        today_str = today_key()

        months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        grid_text = Text()
        grid_text.append(f"\n  ◂  {self.year}  ▸  ", style="bold")
        grid_text.append("(h/l to change year)\n\n", style="dim")

        d = date(self.year, 1, 1)
        while d.weekday() != 0:
            d -= timedelta(days=1)

        end = date(self.year, 12, 31)
        weeks = []
        while d <= end or len(weeks) < 52:
            week = []
            for _ in range(7):
                week.append(d)
                d += timedelta(days=1)
            weeks.append(week)
            if d > end and len(weeks) >= 52:
                break

        day_labels = ["Mo","Tu","We","Th","Fr","Sa","Su"]
        for row_idx in range(7):
            grid_text.append(f"  {day_labels[row_idx]} ", style="dim")
            for week in weeks:
                day = week[row_idx]
                dk = day.isoformat()
                if day.year != self.year:
                    grid_text.append("  ")
                elif dk in year_data:
                    color = day_color(year_data[dk])
                    if dk == today_str:
                        grid_text.append("██", style=f"bold {color} underline")
                    else:
                        grid_text.append("██", style=color)
                elif dk == today_str:
                    grid_text.append("▒▒", style="bold white")
                elif day > date.today():
                    grid_text.append("░░", style="#333333")
                else:
                    grid_text.append("░░", style="#1e2128")
            grid_text.append("\n")

        self.query_one("#cal-display").update(grid_text)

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
    BINDINGS = [
        Binding("escape", "pop_screen", "Back"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="cycle-display"))
        yield Footer()

    def on_mount(self):
        self.refresh_cycle()

    def refresh_cycle(self):
        next_idx = db.get_next_cycle_index()
        completed = db.get_completed_days()
        today = today_key()

        text = Text("\n")
        text.append("  ROUTINE CYCLE\n", style="bold")
        text.append("  Climbing days insert freely — the cycle only advances on other days.\n\n", style="dim")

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

        text.append("\n")
        text.append("  ─────────────────────────────────────────\n", style="dim")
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
        text.append("\n\n")

        self.query_one("#cycle-display").update(text)


# ── Exercise Info Screen ─────────────────────────────────────

class InfoScreen(Screen):
    BINDINGS = [
        Binding("escape", "pop_screen", "Back"),
        Binding("q", "pop_screen", "Back"),
    ]

    def __init__(self, exercise):
        super().__init__()
        self.exercise = exercise

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="info-display"))
        yield Footer()

    def on_mount(self):
        ex = self.exercise
        text = Text("\n")
        text.append(f"  {ex['name']}\n", style="bold")
        text.append(f"  {ex['detail']}\n", style="dim")
        if ex.get("sets"):
            text.append(f"  {ex['sets']}\n", style="bold #c4895a")
        text.append("\n")
        text.append("  WHY THIS MATTERS\n", style="bold #c4895a")
        text.append("  ─────────────────────────────────────────\n", style="#c4895a")
        text.append(f"  {ex.get('why', 'No description available.')}\n\n")
        self.query_one("#info-display").update(text)


# ── Routine Screen ────────────────────────────────────────────

class RoutineScreen(Screen):
    BINDINGS = [
        Binding("escape", "pop_screen", "Back"),
        Binding("space", "toggle_check", "Toggle"),
        Binding("i", "show_info", "Why?"),
        Binding("d", "mark_done", "Complete Day"),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("j", "cursor_down", "Down", show=False),
    ]

    cursor = reactive(0)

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
        yield VerticalScroll(Static(id="routine-display"))
        yield Footer()

    def on_mount(self):
        # Skip to first selectable item
        while self.cursor < len(self.flat_items) and self._non_selectable(self.flat_items[self.cursor]):
            self.cursor += 1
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
            db.toggle_exercise(item["id"])
            self.refresh_display()

    def action_show_info(self):
        item = self.flat_items[self.cursor] if self.cursor < len(self.flat_items) else None
        if item and item["type"] == "exercise":
            self.app.push_screen(InfoScreen(item["exercise"]))

    def action_mark_done(self):
        completed = db.get_completed_days()
        if self.date_key in completed:
            db.remove_completed(self.date_key)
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

        text = Text("\n")
        text.append(f"  {r['icon']} {r['label']}", style=f"bold {color}")
        if is_done:
            text.append("  ✓ COMPLETED", style="bold green")
        text.append(f"\n  {r['subtitle']}\n", style="dim")

        # Core progress bar
        bar_width = 28
        filled = int((core_checked / total_core) * bar_width) if total_core > 0 else 0
        bar_color = "green" if core_checked == total_core else color
        text.append("  core  ")
        text.append("█" * filled, style=bar_color)
        text.append("░" * (bar_width - filled), style="#333333")
        text.append(f" {core_checked}/{total_core}", style="dim")

        # Bonus indicator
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
            text.append("  [d] Undo completion", style="dim")
        else:
            text.append("  [d] Mark day complete", style="bold green")
        text.append("   [i] Why this exercise?\n\n", style="dim")

        self.query_one("#routine-display").update(text)


# ── Main Screen ──────────────────────────────────────────────

class MainScreen(Screen):
    BINDINGS = [
        Binding("1", "open_climbing", "Climbing"),
        Binding("2", "open_training_a", "Training A"),
        Binding("3", "open_training_b", "Training B"),
        Binding("4", "open_flex", "Flex"),
        Binding("5", "open_recovery", "Recovery"),
        Binding("r", "log_rest", "Rest"),
        Binding("c", "open_cycle", "Cycle"),
        Binding("y", "open_calendar", "Calendar"),
        Binding("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="main-display"))
        yield Footer()

    def on_mount(self):
        self.refresh_main()

    def on_screen_resume(self):
        self.refresh_main()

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

        for i, key in enumerate(DAY_ORDER, 1):
            r = ROUTINES[key]
            is_done = today_type == key
            is_suggested = suggested_type == key
            num_style = f"bold {r['color']}"
            text.append(f"  [{i}] ", style=num_style)
            text.append(f"{r['icon']} {r['label']}", style="bold green" if is_done else "bold")
            text.append(f"  {r['subtitle']}", style="dim")
            if is_done:
                text.append("  ✓", style="green")
            elif is_suggested:
                text.append("  ←", style=r["color"])
            text.append("\n")

        # Rest option
        is_rest_done = today_type == "rest"
        is_rest_suggested = suggested_type == "rest"
        text.append(f"  [r] ", style=f"bold {REST_INFO['color']}")
        text.append(f"{REST_INFO['icon']} {REST_INFO['label']}", style="bold green" if is_rest_done else "bold")
        if is_rest_done:
            text.append("  ✓", style="green")
        elif is_rest_suggested:
            text.append("  ←", style=REST_INFO["color"])
        text.append("\n")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  [c] Cycle   ", style="dim")
        text.append("[y] Calendar   ", style="dim")
        text.append("[q] Quit\n\n", style="dim")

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

    def action_open_calendar(self):
        self.app.push_screen(CalendarScreen())


# ── App ──────────────────────────────────────────────────────

class SendIt(App):
    TITLE = "SEND IT"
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
    """

    def on_mount(self):
        self.push_screen(MainScreen())


def main():
    app = SendIt()
    app.run()


if __name__ == "__main__":
    main()
