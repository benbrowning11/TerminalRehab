from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Header, Footer, Static
from textual.reactive import reactive
from rich.text import Text

import settings


_ROUTINE_KEYS = [
    ("Climbing",          "climbing"),
    ("Training A",        "training_a"),
    ("Training B",        "training_b"),
    ("Flex",              "flex"),
    ("Recovery",          "recovery"),
    ("Pre-Sleep General", "presleep_general"),
    ("Pre-Sleep Splits",  "presleep_splits"),
    ("Pre-Sleep Upper",   "presleep_upper"),
]

_ITEMS = [
    {"type": "header",         "label": "Timer"},
    {"type": "toggle",         "label": "Sound enabled",    "key": "sound_enabled"},
    {"type": "toggle",         "label": "Auto-advance sets", "key": "auto_advance"},

    {"type": "header",         "label": "Rate after timer"},
    {"type": "enabled_toggle", "label": "Enabled",           "parent": "prompt_on_timer"},
    *[{"type": "nested", "label": lbl, "parent": "prompt_on_timer", "key": key}
      for lbl, key in _ROUTINE_KEYS],

    {"type": "header",         "label": "Rate after session complete"},
    {"type": "enabled_toggle", "label": "Enabled",           "parent": "prompt_on_completion"},
    *[{"type": "nested", "label": lbl, "parent": "prompt_on_completion", "key": key}
      for lbl, key in _ROUTINE_KEYS],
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
        elif item["type"] == "enabled_toggle":
            parent = dict(s[item["parent"]])
            parent["enabled"] = not parent["enabled"]
            settings.save(**{item["parent"]: parent})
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
                check = "✓" if val else "○"
                check_style = "bold green" if val else "dim"
                text.append(prefix)
                text.append(f"[{check}]", style=check_style)
                text.append(f"  {item['label']}\n", style=label_style)

            elif item["type"] == "enabled_toggle":
                val = s[item["parent"]]["enabled"]
                check = "✓" if val else "○"
                check_style = "bold green" if val else "dim"
                text.append(prefix)
                text.append(f"[{check}]", style=check_style)
                text.append(f"  {item['label']}\n", style=label_style)

            elif item["type"] == "nested":
                section_enabled = s[item["parent"]]["enabled"]
                val = s[item["parent"]][item["key"]]
                check = "✓" if val else "○"
                if section_enabled:
                    check_style = "bold green" if val else "dim"
                    name_style = label_style
                else:
                    check_style = "dim"
                    name_style = "dim"
                text.append("  " + prefix)
                text.append(f"[{check}]", style=check_style)
                text.append(f"  {item['label']}\n", style=name_style)

            sel_idx += 1

        text.append("\n  [j/k] navigate   [space] toggle   [q] back\n", style="dim")
        self.query_one("#settings-display").update(text)
