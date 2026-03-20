from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from rich.text import Text

from routines import ROUTINES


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

    def compose(self):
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
        from screens.routine import RoutineScreen
        self.app.pop_screen()
        self.app.push_screen(RoutineScreen(self.day_type))

    def action_dismiss(self):
        self.app.pop_screen()
