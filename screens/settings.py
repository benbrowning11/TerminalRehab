from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Header, Footer, Static
from textual.reactive import reactive
from rich.text import Text

import settings


_ITEMS = [
    {"type": "header", "label": "Timer"},
    {"type": "toggle", "label": "Sound enabled",    "key": "sound_enabled"},
    {"type": "toggle", "label": "Auto-advance sets", "key": "auto_advance"},
    {"type": "header", "label": "Difficulty prompt — shown after timer completes"},
    {"type": "nested", "label": "Climbing",          "parent": "difficulty_prompt", "key": "climbing"},
    {"type": "nested", "label": "Training A",         "parent": "difficulty_prompt", "key": "training_a"},
    {"type": "nested", "label": "Training B",         "parent": "difficulty_prompt", "key": "training_b"},
    {"type": "nested", "label": "Flex",               "parent": "difficulty_prompt", "key": "flex"},
    {"type": "nested", "label": "Recovery",           "parent": "difficulty_prompt", "key": "recovery"},
    {"type": "nested", "label": "Pre-Sleep General",  "parent": "difficulty_prompt", "key": "presleep_general"},
    {"type": "nested", "label": "Pre-Sleep Splits",   "parent": "difficulty_prompt", "key": "presleep_splits"},
    {"type": "nested", "label": "Pre-Sleep Upper",    "parent": "difficulty_prompt", "key": "presleep_upper"},
]

_SELECTABLES = [item for item in _ITEMS if item["type"] != "header"]


class SettingsScreen(Screen):
    BINDINGS = [
        Binding("k", "cursor_up", "Up", show=False),
        Binding("j", "cursor_down", "Down", show=False),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
        Binding("space", "toggle_item", "Toggle"),
    ]

    cursor = reactive(0)

    def compose(self):
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="settings-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_display()

    def on_key(self, event):
        if event.key in ("escape", "q"):
            self.app.pop_screen()

    def action_cursor_up(self):
        if self.cursor > 0:
            self.cursor -= 1
            self.refresh_display()

    def action_cursor_down(self):
        if self.cursor < len(_SELECTABLES) - 1:
            self.cursor += 1
            self.refresh_display()

    def action_toggle_item(self):
        item = _SELECTABLES[self.cursor]
        s = settings.load()
        if item["type"] == "toggle":
            settings.save(**{item["key"]: not s[item["key"]]})
        elif item["type"] == "nested":
            parent = dict(s[item["parent"]])
            parent[item["key"]] = not parent[item["key"]]
            settings.save(**{item["parent"]: parent})
        self.refresh_display()

    def refresh_display(self):
        s = settings.load()
        sel_idx = 0
        text = Text("\n")

        for item in _ITEMS:
            if item["type"] == "header":
                text.append(f"\n  ── {item['label']} ", style="bold #7a8bb8")
                text.append("──\n", style="bold #7a8bb8")
                continue

            is_cursor = sel_idx == self.cursor
            prefix = " ▸ " if is_cursor else "   "
            label_style = "bold reverse" if is_cursor else "bold"

            if item["type"] == "toggle":
                val = s[item["key"]]
            else:
                val = s[item["parent"]][item["key"]]

            check = "✓" if val else "○"
            check_style = "bold green" if val else "dim"

            text.append(prefix)
            text.append(f"[{check}]", style=check_style)
            text.append(f"  {item['label']}\n", style=label_style)

            sel_idx += 1

        text.append("\n  [j/k] navigate   [space] toggle   [q] back\n", style="dim")
        self.query_one("#settings-display").update(text)
