from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static, Digits
from rich.text import Text

from exercise_how import HOW_TO
import sounds
import settings


DEFAULT_REST = 5  # seconds between phases when exercise doesn't specify


def exercise_timer_phases(ex):
    """Return [{label, seconds, kind, dot}] phases or None if not a timed exercise.

    kind is "work" or "rest". dot marks the first phase of each logical block
    (used for the progress dots display).
    """
    duration = ex.get("duration")
    rep_duration = ex.get("rep_duration")
    if not duration and not rep_duration:
        return None

    sets = ex.get("sets") or 1
    reps = ex.get("reps") or 1
    sides = ex.get("sides", False)
    rest = ex.get("rest")                      # rest between sets (None = DEFAULT_REST)
    rest_between_reps = ex.get("rest_between_reps")
    rest_between_sides = ex.get("rest_between_sides")

    phases = []

    def add_work(label):
        if rep_duration:
            for r in range(reps):
                rep_label = f"{label} — Rep {r + 1}" if reps > 1 else label
                phases.append({"label": rep_label, "seconds": rep_duration, "kind": "work", "dot": r == 0})
                if rest_between_reps and r < reps - 1:
                    phases.append({"label": "Rest", "seconds": rest_between_reps, "kind": "rest", "dot": False})
        else:
            phases.append({"label": label, "seconds": duration, "kind": "work", "dot": True})

    for s in range(sets):
        set_prefix = f"Set {s + 1} of {sets} — " if sets > 1 else ""

        if sides:
            for side_i, side_name in enumerate(["Left side", "Right side"]):
                add_work(f"{set_prefix}{side_name}")
                if side_i == 0:
                    sr = rest_between_sides if rest_between_sides is not None else DEFAULT_REST
                    phases.append({"label": "Switch sides", "seconds": sr, "kind": "rest", "dot": False})
        else:
            label = set_prefix.rstrip(" — ") if set_prefix else "Hold"
            add_work(label)

        if s < sets - 1:
            set_rest = rest if rest is not None else DEFAULT_REST
            phases.append({"label": "Rest", "seconds": set_rest, "kind": "rest", "dot": False})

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
        Binding("a", "toggle_auto", "Auto"),
        Binding("b", "toggle_sound", "Sound"),
        Binding("escape", "close_timer", "Close"),
        Binding("q", "close_timer", "Close"),
    ]

    def __init__(self, exercise, phases, show_difficulty=True):
        super().__init__()
        self.exercise = exercise
        self.exercise_name = exercise["name"]
        self.detail = exercise.get("detail", "")
        # Prepend a "Get ready" phase: 4 sec, beeps at 3/2/1, auto-advances to first work
        self.phases = [{"label": "Get ready", "seconds": 4, "kind": "rest", "dot": False}] + phases
        self.phase_idx = 0
        self.remaining = self.phases[0]["seconds"]
        self.paused = False  # pre-start countdown runs automatically
        self.complete = False
        s = settings.load()
        self.auto_advance = s["auto_advance"]
        self.sound_enabled = s["sound_enabled"]
        self.show_difficulty = show_difficulty
        self.pending_effort = None
        self.pending_flagged = False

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
        # Countdown beeps: fire during rest phases to signal the next work phase is coming
        if self.sound_enabled and self.remaining in (3, 2, 1):
            current = self.phases[self.phase_idx]
            if current["kind"] == "rest" and self.phase_idx + 1 < len(self.phases):
                sounds.play_tick()
        if self.remaining <= 0:
            self._advance_phase()
        self.refresh_display()

    def _advance_phase(self):
        finished_kind = self.phases[self.phase_idx]["kind"]
        self.phase_idx += 1
        if self.phase_idx >= len(self.phases):
            self.complete = True
            self.remaining = 0
            if self.sound_enabled:
                sounds.play_all_done()
        else:
            self.remaining = self.phases[self.phase_idx]["seconds"]
            if self.phases[self.phase_idx]["kind"] == "work" and not self.auto_advance:
                self.paused = True
            if self.sound_enabled and finished_kind == "work":
                sounds.play_phase_done()

    def action_advance(self):
        if self.complete:
            self.dismiss({"completed": True, "effort": self.pending_effort, "flagged": self.pending_flagged})
        else:
            self.paused = not self.paused
            self.refresh_display()

    def on_key(self, event):
        if not self.complete or not self.show_difficulty:
            return
        if event.key in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0"):
            self.pending_effort = 10 if event.key == "0" else int(event.key)
            self.dismiss({"completed": True, "effort": self.pending_effort, "flagged": self.pending_flagged})
        elif event.key == "f":
            self.pending_flagged = not self.pending_flagged
            self.refresh_display()

    def action_toggle_auto(self):
        self.auto_advance = not self.auto_advance
        settings.save(auto_advance=self.auto_advance)
        self.refresh_display()

    def action_toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        settings.save(sound_enabled=self.sound_enabled)
        self.refresh_display()

    def action_close_timer(self):
        self.dismiss({"completed": self.complete, "effort": self.pending_effort, "flagged": self.pending_flagged})

    def _fmt(self, secs):
        m, s = divmod(max(secs, 0), 60)
        return f"{m}:{s:02d}"

    def _dots(self):
        t = Text(justify="center")
        dot_indices = [i for i, p in enumerate(self.phases) if p["dot"]]
        for dot_i, i in enumerate(dot_indices):
            if dot_i > 0:
                t.append("   ")
            next_dot = dot_indices[dot_i + 1] if dot_i + 1 < len(dot_indices) else len(self.phases)
            if self.phase_idx >= next_dot:
                t.append("✓", style="bold green")
            elif self.phase_idx >= i:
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

        auto_label = Text(justify="center")
        auto_label.append("[a] auto: ", style="dim")
        auto_label.append("ON  " if self.auto_advance else "off  ", style="bold green" if self.auto_advance else "dim")
        auto_label.append("[b] sound: ", style="dim")
        auto_label.append("ON" if self.sound_enabled else "off", style="bold green" if self.sound_enabled else "dim")

        if self.complete:
            phase_label.update(Text("✓  Complete!", style="bold green", justify="center"))
            digits.update("0:00")
            digits.styles.color = "green"

            if self.show_difficulty:
                effort_text = Text(justify="center")
                effort_text.append("How did that feel?  ", style="dim")
                effort_text.append("[1-9]", style="dim")
                effort_text.append(" effort  ", style="dim")
                effort_text.append("[0]", style="dim")
                effort_text.append(" = 10/10", style="dim")
                if self.pending_effort is not None:
                    effort_text.append(f"   →  {self.pending_effort}/10", style="bold white")
                status.update(effort_text)

                flag_text = Text(justify="center")
                flag_text.append("[f] Pain: ", style="dim")
                if self.pending_flagged:
                    flag_text.append("⚑ flagged", style="bold red")
                else:
                    flag_text.append("○", style="dim")
                flag_text.append("     [space/q] skip", style="dim")
                dots.update(flag_text)
            else:
                status.update("")
                dots.update(Text("[space] close   [q] close", style="dim", justify="center"))
            hint.update("")
            return

        current = self.phases[self.phase_idx]
        is_rest = current["kind"] == "rest"
        label = current["label"]
        time_str = self._fmt(self.remaining)

        if is_rest:
            phase_label.update(Text(label, style="bold #c4895a", justify="center"))
            digits.update(time_str)
            digits.styles.color = "#c4895a"
            if self.paused:
                status.update(Text("PAUSED — press space to continue", style="bold yellow", justify="center"))
            else:
                status.update(Text("Resting", style="dim", justify="center"))
            dots.update(self._dots())
            hint.update(auto_label)
        else:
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
            hint.update(auto_label)
