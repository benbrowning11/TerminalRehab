from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Header, Footer, Static
from textual.reactive import reactive
from rich.text import Text

import db


class ReviewScreen(Screen):
    BINDINGS = [
        Binding("d", "confirm", "Done"),
        Binding("f", "toggle_flag", "Flag pain"),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("j", "cursor_down", "Down", show=False),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
    ]

    cursor = reactive(0)

    def __init__(self, day_type, date_key, exercises):
        super().__init__()
        self.day_type = day_type
        self.date_key = date_key
        self.exercises = exercises

    def compose(self):
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="review-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_display()

    def on_key(self, event):
        if event.key in ("escape", "q"):
            self.dismiss(False)
        elif event.key in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0"):
            self._set_effort(10 if event.key == "0" else int(event.key))

    def _set_effort(self, effort):
        if not self.exercises:
            return
        ex = self.exercises[self.cursor]
        db.upsert_exercise_log(self.date_key, self.day_type, ex["name"], effort=effort)
        if self.cursor < len(self.exercises) - 1:
            self.cursor += 1
        self.refresh_display()

    def action_toggle_flag(self):
        if not self.exercises:
            return
        ex = self.exercises[self.cursor]
        log = db.get_exercise_log(self.date_key, self.day_type, ex["name"])
        currently_flagged = log["flagged"] if log else False
        db.upsert_exercise_log(self.date_key, self.day_type, ex["name"], flagged=not currently_flagged)
        self.refresh_display()

    def action_cursor_up(self):
        if self.cursor > 0:
            self.cursor -= 1
            self.refresh_display()

    def action_cursor_down(self):
        if self.cursor < len(self.exercises) - 1:
            self.cursor += 1
            self.refresh_display()

    def action_confirm(self):
        self.dismiss(True)

    def refresh_display(self):
        text = Text("\n")
        text.append("  Session Review\n", style="bold white")
        text.append("  Rate how each exercise felt — or press [d] to skip\n\n", style="dim")

        if not self.exercises:
            text.append("  No completed exercises to review.\n\n", style="dim")
            text.append("  [d] Mark complete\n", style="bold green")
            self.query_one("#review-display").update(text)
            return

        for i, ex in enumerate(self.exercises):
            is_cursor = i == self.cursor
            log = db.get_exercise_log(self.date_key, self.day_type, ex["name"])
            effort = log["effort"] if log else None
            flagged = log["flagged"] if log else False

            prefix = " ▸ " if is_cursor else "   "
            name_style = "bold reverse" if is_cursor else "bold"

            text.append(prefix)
            text.append(f"{ex['name']}", style=name_style)
            if effort:
                text.append(f"  {effort}/10", style="#888888")
            else:
                text.append("  —", style="dim")
            if flagged:
                text.append("  ⚑", style="bold red")
            text.append("\n")

        text.append("\n  [1-9] effort  [0]=10  [f] Pain flag  [j/k] navigate\n", style="dim")
        text.append("  [d] Confirm & mark complete   [q] Cancel\n", style="dim")
        self.query_one("#review-display").update(text)
