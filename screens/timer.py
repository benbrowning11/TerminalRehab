from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static, Digits
from rich.text import Text

from exercise_how import HOW_TO


PREP_SECONDS = 5


def exercise_timer_phases(ex):
    """Return [(label, seconds), ...] or None if not a timed exercise."""
    duration = ex.get("duration")
    if not duration:
        return None
    sets = ex.get("sets") or 1
    sides = ex.get("sides", False)

    phases = []
    for s in range(sets):
        prefix = f"Set {s + 1} of {sets} — " if sets > 1 else ""
        if sides:
            phases.append((f"{prefix}Left side", duration))
            phases.append((f"{prefix}Right side", duration))
        else:
            label = prefix.rstrip(" — ") if prefix else "Hold"
            phases.append((label, duration))
    return phases or None


class TimerScreen(ModalScreen):
    DEFAULT_CSS = """
    TimerScreen {
        align: center middle;
    }
    #timer-layout {
        width: 120;
        height: 38;
        border: round #555555;
        background: $surface;
    }
    #timer-left {
        width: 1fr;
        height: 100%;
        align: center middle;
        background: #1a1f2e;
        border-right: solid #333333;
    }
    #timer-right {
        width: 1fr;
        height: 100%;
        padding: 1 2;
    }
    #phase-label {
        width: 100%;
        text-align: center;
        content-align: center middle;
        background: transparent;
    }
    #timer-digits {
        width: 100%;
        text-align: center;
        content-align: center middle;
        margin: 1 0;
        background: transparent;
    }
    #timer-status {
        width: 100%;
        text-align: center;
        content-align: center middle;
        background: transparent;
    }
    #timer-dots {
        width: 100%;
        text-align: center;
        content-align: center middle;
        margin: 1 0;
        background: transparent;
    }
    #timer-hint {
        width: 100%;
        text-align: center;
        content-align: center middle;
        background: transparent;
    }
    """

    BINDINGS = [
        Binding("space", "advance", "Start / Pause"),
        Binding("escape", "close_timer", "Close"),
        Binding("q", "close_timer", "Close"),
    ]

    def __init__(self, exercise, phases):
        super().__init__()
        self.exercise = exercise
        self.exercise_name = exercise["name"]
        self.detail = exercise.get("detail", "")
        self.phases = phases
        self.phase_idx = 0
        self.remaining = phases[0][1]
        self.is_prep = False
        self.paused = True
        self.complete = False

    def compose(self):
        with Horizontal(id="timer-layout"):
            with Vertical(id="timer-left"):
                yield Static("", id="phase-label")
                yield Digits("0:00", id="timer-digits")
                yield Static("", id="timer-status")
                yield Static("", id="timer-dots")
                yield Static("", id="timer-hint")
            with VerticalScroll(id="timer-right", can_focus=False):
                yield Static(id="timer-info-panel")

    def on_mount(self):
        self._render_info_panel()
        self.refresh_display()
        self.set_interval(1.0, self._tick)

    def _render_info_panel(self):
        ex = self.exercise
        text = Text("\n")
        text.append(f"{ex['name']}\n", style="bold")
        if ex.get("sets"):
            text.append(f"{ex['sets']}\n", style="bold #c4895a")
        text.append("\n")

        text.append("HOW TO DO IT\n", style="bold white")
        text.append("─────────────────────────────────────────\n", style="#555555")
        how = HOW_TO.get(ex["name"], ex.get("detail", "No instructions available yet."))
        for line in how.splitlines():
            text.append(f"{line}\n")
        text.append("\n")

        text.append("WHY THIS MATTERS\n", style="bold #c4895a")
        text.append("─────────────────────────────────────────\n", style="#c4895a")
        text.append(f"{ex.get('why', '')}\n\n")
        self.query_one("#timer-info-panel").update(text)

    def _tick(self):
        if self.paused or self.complete:
            return
        self.remaining -= 1
        if self.remaining <= 0:
            if self.is_prep:
                self._start_phase()
            else:
                self._end_phase()
        self.refresh_display()

    def _start_phase(self):
        self.is_prep = False
        self.remaining = self.phases[self.phase_idx][1]

    def _end_phase(self):
        self.phase_idx += 1
        if self.phase_idx >= len(self.phases):
            self.complete = True
            self.remaining = 0
        else:
            self.is_prep = True
            self.remaining = PREP_SECONDS

    def action_advance(self):
        if self.complete:
            self.app.pop_screen()
        elif self.is_prep:
            self._start_phase()
            self.paused = False
            self.refresh_display()
        else:
            self.paused = not self.paused
            self.refresh_display()

    def action_close_timer(self):
        self.app.pop_screen()

    def _fmt(self, secs):
        m, s = divmod(max(secs, 0), 60)
        return f"{m}:{s:02d}"

    def _dots(self):
        t = Text(justify="center")
        for i in range(len(self.phases)):
            if i > 0:
                t.append("   ")
            if i < self.phase_idx:
                t.append("✓", style="bold green")
            elif i == self.phase_idx:
                t.append("●", style="bold white")
            else:
                t.append("○", style="dim")
        return t

    def refresh_display(self):
        digits = self.query_one("#timer-digits", Digits)
        phase_label = self.query_one("#phase-label", Static)
        status = self.query_one("#timer-status", Static)
        dots = self.query_one("#timer-dots", Static)
        hint = self.query_one("#timer-hint", Static)

        if self.complete:
            phase_label.update(Text("✓  Complete!", style="bold green", justify="center"))
            digits.update("0:00")
            digits.styles.color = "green"
            status.update("")
            dots.update("")
            hint.update(Text("[space] close   [q] close", style="dim", justify="center"))

        elif self.is_prep:
            next_label = self.phases[self.phase_idx][0]
            phase_label.update(Text(next_label, style="bold #c4895a", justify="center"))
            digits.update(str(self.remaining))
            digits.styles.color = "white"
            status.update(Text("Get ready", style="dim", justify="center"))
            dots.update(self._dots())
            hint.update(Text("[space] start now   [q] close", style="dim", justify="center"))

        else:
            label = self.phases[self.phase_idx][0]
            time_str = self._fmt(self.remaining)

            if self.remaining <= 5:
                color = "red"
            elif self.remaining <= 15:
                color = "yellow"
            else:
                color = "green"

            phase_label.update(Text(label, style="bold #7a8bb8", justify="center"))
            digits.update(time_str)
            digits.styles.color = color

            if self.paused:
                status.update(Text("PAUSED — press space to start", style="bold yellow", justify="center"))
            else:
                status.update("")

            dots.update(self._dots())
            hint.update(Text("[space] pause   [q] close", style="dim", justify="center"))
