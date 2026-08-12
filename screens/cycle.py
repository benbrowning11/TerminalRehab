from datetime import date, timedelta

from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from rich.text import Text

import db
from routines import ROUTINES, REST_INFO, CYCLE, CYCLE_LABELS
from helpers import today_key, day_color


class CycleScreen(Screen):

    def compose(self):
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="cycle-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_cycle()

    def on_screen_resume(self):
        self.refresh_cycle()

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()
        elif event.key in ("enter", "space"):
            event.stop()
            from screens.routine import RoutineScreen
            suggested = db.get_suggested_type()
            if suggested in ROUTINES:
                self.app.push_screen(RoutineScreen(suggested))

    def refresh_cycle(self):
        next_idx = db.get_next_cycle_index()
        completed = db.get_completed_days()
        today = today_key()

        text = Text("\n")
        text.append("  ROUTINE CYCLE\n", style="bold")
        text.append("  Climbing and shoulder rehab insert freely — they never advance the cycle.\n\n", style="dim")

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
