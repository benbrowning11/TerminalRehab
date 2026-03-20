from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from rich.text import Text

from exercise_how import HOW_TO


class InfoScreen(Screen):

    def __init__(self, exercise):
        super().__init__()
        self.exercise = exercise

    def compose(self):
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
