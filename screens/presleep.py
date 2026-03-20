from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from textual.reactive import reactive
from rich.text import Text

from routines import ROUTINES, PRESLEEP_TYPES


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

    def compose(self):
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
        from screens.routine import RoutineScreen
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
            name_style = "bold reverse" if is_cursor else "bold"
            text.append(prefix)
            text.append(f"{r['label']}", style=name_style)
            text.append(f"\n     {r['subtitle']}\n", style="dim")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  [j/k] navigate   [enter] open   [escape] back\n\n", style="dim")
        self.query_one("#presleep-menu").update(text)
