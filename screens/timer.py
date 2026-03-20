import re

from textual.binding import Binding
from textual.screen import ModalScreen
from textual.widgets import Static
from rich.text import Text


PREP_SECONDS = 5


def parse_timer_phases(sets_str):
    """Return [(label, seconds), ...] or None if not a timed exercise."""
    if not sets_str:
        return None
    s = sets_str.strip().lower().replace(" ", "")

    # "90s/side", "30s/side"
    m = re.match(r'^(\d+)s/side$', s)
    if m:
        secs = int(m.group(1))
        return [("Left side", secs), ("Right side", secs)]

    # "2min"
    m = re.match(r'^(\d+)min$', s)
    if m:
        return [("Hold", int(m.group(1)) * 60)]

    # "90s"
    m = re.match(r'^(\d+)s$', s)
    if m:
        return [("Hold", int(m.group(1)))]

    # "3×20s" or "3x20s"
    m = re.match(r'^(\d+)[x×](\d+)s$', s)
    if m:
        reps, secs = int(m.group(1)), int(m.group(2))
        return [(f"Set {i + 1} of {reps}", secs) for i in range(reps)]

    # "3×20s/side"
    m = re.match(r'^(\d+)[x×](\d+)s/side$', s)
    if m:
        reps, secs = int(m.group(1)), int(m.group(2))
        phases = []
        for i in range(reps):
            phases.append((f"Set {i + 1} — Left", secs))
            phases.append((f"Set {i + 1} — Right", secs))
        return phases

    return None


class TimerScreen(ModalScreen):
    DEFAULT_CSS = """
    TimerScreen {
        align: center middle;
    }
    #timer-box {
        width: 58;
        height: 24;
        border: round #555555;
        background: $surface;
        padding: 1 3;
        content-align: center middle;
    }
    """

    BINDINGS = [
        Binding("space", "advance", "Start / Pause"),
        Binding("escape", "close_timer", "Close"),
        Binding("q", "close_timer", "Close"),
    ]

    def __init__(self, exercise_name, detail, phases):
        super().__init__()
        self.exercise_name = exercise_name
        self.detail = detail
        self.phases = phases
        self.phase_idx = 0
        self.remaining = phases[0][1]
        self.is_prep = False
        self.paused = False
        self.complete = False

    def compose(self):
        yield Static(id="timer-box")

    def on_mount(self):
        self.refresh_display()
        self.set_interval(1.0, self._tick)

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

    def _dots(self, t):
        for i in range(len(self.phases)):
            if i > 0:
                t.append("   ")
            if i < self.phase_idx:
                t.append("✓", style="bold green")
            elif i == self.phase_idx:
                t.append("●", style="bold white")
            else:
                t.append("○", style="dim")

    def refresh_display(self):
        t = Text(justify="center")

        if self.complete:
            t.append("\n\n")
            t.append("✓  Complete!\n", style="bold green")
            t.append("\n")
            t.append(f"{self.exercise_name}\n", style="bold")
            t.append("\n\n\n")
            t.append("[space] close   [q] close", style="dim")

        elif self.is_prep:
            next_label = self.phases[self.phase_idx][0]
            t.append("\n")
            t.append(f"{next_label}\n", style="bold #c4895a")
            t.append("\n")
            t.append("Get ready\n", style="dim")
            t.append("\n")
            t.append(f"{self.remaining}\n", style="bold white")
            t.append("\n")
            self._dots(t)
            t.append("\n\n")
            t.append(f"{self.exercise_name}\n", style="bold")
            if self.detail:
                t.append(f"{self.detail}\n", style="dim italic")
            t.append("\n")
            t.append("[space] start now   [q] close", style="dim")

        else:
            phase_label = self.phases[self.phase_idx][0]
            time_str = self._fmt(self.remaining)
            if self.remaining <= 5:
                time_style = "bold red"
            elif self.remaining <= 15:
                time_style = "bold yellow"
            else:
                time_style = "bold green"

            t.append("\n")
            t.append(f"{phase_label}\n", style="bold #7a8bb8")
            t.append("\n")
            if self.paused:
                t.append(f"{time_str}  PAUSED\n", style=time_style)
            else:
                t.append(f"{time_str}\n", style=time_style)
            t.append("\n")
            self._dots(t)
            t.append("\n\n")
            t.append(f"{self.exercise_name}\n", style="bold")
            if self.detail:
                t.append(f"{self.detail}\n", style="dim italic")
            t.append("\n")
            t.append("[space] pause   [q] close", style="dim")

        self.query_one("#timer-box").update(t)
