#!/usr/bin/env python3
"""
SEND IT — climbing prehab & strength tracker
A keyboard-driven TUI for Omarchy / Hyprland
"""

from datetime import date, timedelta
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.widgets import Header, Footer, Static, Label, ListView, ListItem, Button
from textual.screen import Screen
from textual.reactive import reactive
from textual import on
from rich.text import Text
from rich.table import Table
from rich.panel import Panel
from rich.console import Group
from rich import box

import db
from routines import ROUTINES, WEEKLY_SCHEDULE, DAY_ORDER

# ── Helpers ──────────────────────────────────────────────────

def today_key():
    return date.today().isoformat()

def day_color(day_type):
    if day_type and day_type in ROUTINES:
        return ROUTINES[day_type]["color"]
    return "#555555"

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

        # Build the grid
        months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        grid_text = Text()
        grid_text.append(f"\n  ◂  {self.year}  ▸  ", style="bold")
        grid_text.append("(h/l to change year)\n\n", style="dim")

        # GitHub-style: 7 rows (Mon-Sun), ~52 columns (weeks)
        d = date(self.year, 1, 1)
        # Rewind to Monday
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

        # Legend
        legend = Text("\n  ")
        legend.append("░░", style="#1e2128")
        legend.append(" Empty  ")
        for key, r in ROUTINES.items():
            legend.append("██", style=r["color"])
            legend.append(f" {r['label']}  ")
        legend.append("▒▒", style="white")
        legend.append(" Today")
        self.query_one("#cal-legend").update(legend)

        # Monthly summary
        monthly = Text("\n")
        for mi, m in enumerate(months):
            count = sum(1 for dk, dt in year_data.items() if dk.startswith(f"{self.year}-{mi+1:02d}"))
            style = "bold green" if count > 0 else "dim"
            monthly.append(f"  {m}: ", style="dim")
            monthly.append(f"{count}", style=style)
            if (mi + 1) % 4 == 0:
                monthly.append("\n")
        monthly.append("\n")
        self.query_one("#cal-monthly").update(monthly)


# ── Week Screen ──────────────────────────────────────────────

class WeekScreen(Screen):
    BINDINGS = [
        Binding("escape", "pop_screen", "Back"),
        Binding("enter", "select_day", "Open"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(
            Static(id="week-display"),
        )
        yield Footer()

    def on_mount(self):
        self.refresh_week()

    def refresh_week(self):
        current_dow = (date.today().weekday())  # 0=Mon

        text = Text("\n")
        text.append("  WEEKLY SCHEDULE\n", style="bold")
        text.append("  Home from uni — 1-2 climbing sessions\n\n", style="dim")

        for i, entry in enumerate(WEEKLY_SCHEDULE):
            is_today = i == current_dow
            routine = ROUTINES.get(entry["type"]) if entry["type"] else None
            color = day_color(entry["type"])

            marker = "▸ " if is_today else "  "
            day_style = f"bold {color}" if is_today else color

            text.append(marker)
            text.append(f"{entry['day']:<11}", style=day_style)

            if routine:
                text.append(f"{routine['icon']} {routine['label']}", style="bold" if is_today else "")
            else:
                text.append("  Full Rest", style="dim")

            text.append(f"  {entry['note']}", style="dim italic")

            if is_today:
                text.append("  ← TODAY", style="bold yellow")

            text.append("\n")

        text.append("\n")
        text.append("  ─────────────────────────────────────────\n", style="dim")
        text.append("  3× strength ", style="bold")
        text.append("(Mon, Thu)  ", style="dim")
        text.append("1-2× climbing ", style="bold")
        text.append("(Wed, Sat)\n", style="dim")
        text.append("  2× recovery ", style="bold")
        text.append("(Tue, Fri)  ", style="dim")
        text.append("1× full rest ", style="bold")
        text.append("(Sun)\n", style="dim")
        text.append("  Saturday is flexible — climb if fresh, easy day if not.\n\n", style="dim italic")

        self.query_one("#week-display").update(text)

    def action_select_day(self):
        self.app.pop_screen()


# ── Exercise Detail Screen (Why This Matters) ───────────────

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

        # Word wrap the why text
        why = ex.get("why", "No description available.")
        text.append(f"  {why}\n\n", style="")

        self.query_one("#info-display").update(text)


# ── Routine Screen (exercise checklist) ──────────────────────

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
        # Flatten exercises with section info
        self.flat_items = []
        for si, section in enumerate(self.routine["sections"]):
            self.flat_items.append({"type": "header", "section": section})
            for ei, ex in enumerate(section["exercises"]):
                self.flat_items.append({
                    "type": "exercise",
                    "exercise": ex,
                    "id": f"{self.date_key}-{si}-{ei}",
                    "si": si,
                    "ei": ei,
                })

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="routine-display"))
        yield Footer()

    def on_mount(self):
        self.refresh_display()

    def watch_cursor(self, value):
        # Skip headers
        while 0 <= value < len(self.flat_items) and self.flat_items[value]["type"] == "header":
            if hasattr(self, '_cursor_direction') and self._cursor_direction == 'up':
                value -= 1
            else:
                value += 1
        if value < 0:
            value = 0
            while value < len(self.flat_items) and self.flat_items[value]["type"] == "header":
                value += 1
        if value >= len(self.flat_items):
            value = len(self.flat_items) - 1
            while value >= 0 and self.flat_items[value]["type"] == "header":
                value -= 1
        self.cursor = value
        self.refresh_display()

    def action_cursor_up(self):
        self._cursor_direction = 'up'
        new = self.cursor - 1
        while new >= 0 and self.flat_items[new]["type"] == "header":
            new -= 1
        if new >= 0:
            self.cursor = new
        self.refresh_display()

    def action_cursor_down(self):
        self._cursor_direction = 'down'
        new = self.cursor + 1
        while new < len(self.flat_items) and self.flat_items[new]["type"] == "header":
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

        total_ex = sum(len(s["exercises"]) for s in r["sections"])
        checked_count = sum(1 for item in self.flat_items if item["type"] == "exercise" and item["id"] in checked)

        text = Text("\n")
        text.append(f"  {r['icon']} {r['label']}", style=f"bold {color}")
        if is_done:
            text.append("  ✓ COMPLETED", style="bold green")
        text.append(f"\n  {r['subtitle']}\n", style="dim")

        # Progress bar
        bar_width = 30
        filled = int((checked_count / total_ex) * bar_width) if total_ex > 0 else 0
        bar_color = "green" if checked_count == total_ex else color
        text.append("  ")
        text.append("█" * filled, style=bar_color)
        text.append("░" * (bar_width - filled), style="#333333")
        text.append(f" {checked_count}/{total_ex}\n\n", style="dim")

        for idx, item in enumerate(self.flat_items):
            is_cursor = idx == self.cursor

            if item["type"] == "header":
                section = item["section"]
                section_exercises = [
                    fi for fi in self.flat_items
                    if fi["type"] == "exercise" and fi.get("id", "").startswith(self.date_key)
                ]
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
        text.append("   [i] Why this exercise?", style="dim")
        text.append("\n\n")

        self.query_one("#routine-display").update(text)


# ── Main Screen ──────────────────────────────────────────────

class MainScreen(Screen):
    BINDINGS = [
        Binding("1", "open_climbing", "Climbing"),
        Binding("2", "open_rest", "Rest Day"),
        Binding("3", "open_easy", "Easy Day"),
        Binding("w", "open_week", "Week"),
        Binding("c", "open_calendar", "Calendar"),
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
        current_dow = date.today().weekday()
        suggested = WEEKLY_SCHEDULE[current_dow]

        text = Text("\n")
        # Stats
        text.append("  STREAK ", style="dim")
        text.append(f"{streak}", style="bold green" if streak > 0 else "dim")
        text.append("   TOTAL ", style="dim")
        text.append(f"{total}", style="bold #c4895a")
        text.append("\n\n")

        # Today status
        text.append(f"  {date.today().strftime('%A, %d %B %Y')}\n", style="bold")
        if today_type:
            r = ROUTINES[today_type]
            text.append(f"  ✓ Completed: {r['icon']} {r['label']}\n\n", style="green")
        elif suggested["type"]:
            r = ROUTINES[suggested["type"]]
            text.append(f"  Suggested: {r['icon']} {r['label']}", style=r["color"])
            text.append(f"  ({suggested['note']})\n\n", style="dim italic")
        else:
            text.append("  Today is a rest day — do nothing!\n\n", style="dim italic")

        # Day type selection
        text.append("  ─────────────────────────────────────────\n", style="dim")
        text.append("  Choose your day:\n\n", style="bold")

        for i, key in enumerate(DAY_ORDER, 1):
            r = ROUTINES[key]
            is_done = today_type == key
            num_style = f"bold {r['color']}"
            text.append(f"  [{i}] ", style=num_style)
            text.append(f"{r['icon']} {r['label']}", style="bold" if not is_done else "bold green")
            text.append(f"  {r['subtitle']}", style="dim")
            if is_done:
                text.append("  ✓", style="green")
            text.append("\n")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  [w] Week schedule  ", style="dim")
        text.append("[c] Calendar  ", style="dim")
        text.append("[q] Quit\n\n", style="dim")

        # Recent activity
        text.append("  LAST 7 DAYS\n  ", style="dim")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            dk = d.isoformat()
            if dk in completed:
                text.append("██", style=day_color(completed[dk]))
            else:
                text.append("░░", style="#1e2128")
            text.append(" ")
        text.append("\n  ", style="")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            text.append(f"{d.strftime('%a')[:2]} ", style="dim")
        text.append("\n\n")

        self.query_one("#main-display").update(text)

    def action_open_climbing(self):
        self.app.push_screen(RoutineScreen("climbing"))

    def action_open_rest(self):
        self.app.push_screen(RoutineScreen("rest"))

    def action_open_easy(self):
        self.app.push_screen(RoutineScreen("easy"))

    def action_open_week(self):
        self.app.push_screen(WeekScreen())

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
