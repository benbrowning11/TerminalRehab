from datetime import date, timedelta

from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from rich.text import Text

import db
from routines import ROUTINES, REST_INFO, DAY_ORDER, PRESLEEP_TYPES
from helpers import today_key, day_color
from screens.routine import RoutineScreen
from screens.presleep import PreSleepMenuScreen
from screens.resume import ResumeScreen
from screens.cycle import CycleScreen
from screens.stats import StatsScreen


class MainScreen(Screen):
    BINDINGS = [
        Binding("1", "open_climbing", "Climbing"),
        Binding("2", "open_training_a", "Training A"),
        Binding("3", "open_training_b", "Training B"),
        Binding("4", "open_flex", "Flex"),
        Binding("5", "open_recovery", "Recovery"),
        Binding("n", "open_presleep", "Pre-Sleep"),
        Binding("r", "log_rest", "Rest"),
        Binding("c", "open_cycle", "Cycle"),
        Binding("s", "open_stats", "Stats"),
        Binding("q", "quit", "Quit"),
    ]

    def compose(self):
        yield Header(show_clock=False)
        yield VerticalScroll(Static(id="main-display"), can_focus=False)
        yield Footer()

    def on_mount(self):
        self.refresh_main()
        self._check_resume()

    def _check_resume(self):
        today = today_key()
        session_type = db.get_session_type(today)
        if not session_type or session_type not in ROUTINES:
            return
        if db.is_routine_completed(today, session_type):
            return
        checked = db.get_checked_exercises(f"{today}-{session_type}")
        r = ROUTINES[session_type]
        total = sum(len(s["exercises"]) for s in r["sections"] if not s.get("bonus", False))
        self.app.push_screen(ResumeScreen(session_type, len(checked), total))

    def on_screen_resume(self):
        self.refresh_main()

    def on_key(self, event) -> None:
        match event.key:
            case "1": self.action_open_climbing()
            case "2": self.action_open_training_a()
            case "3": self.action_open_training_b()
            case "4": self.action_open_flex()
            case "5": self.action_open_recovery()
            case "n": self.action_open_presleep()
            case "r": self.action_log_rest()
            case "c": self.action_open_cycle()
            case "s": self.action_open_stats()
            case "q": self.app.exit()

    def refresh_main(self):
        streak = db.get_streak()
        total = db.get_total()
        completed = db.get_completed_days()
        today = today_key()
        today_done = db.get_all_completed_today(today)
        suggested_type = db.get_suggested_type()

        text = Text("\n")
        text.append("  STREAK ", style="dim")
        text.append(f"{streak}", style="bold green" if streak > 0 else "dim")
        text.append("   TOTAL ", style="dim")
        text.append(f"{total}", style="bold #c4895a")
        text.append("\n\n")

        text.append(f"  {date.today().strftime('%A, %d %B %Y')}\n", style="bold")
        main_done = [t for t in today_done if not t.startswith("presleep")]
        if main_done:
            text.append("  ✓ Done today: ", style="green")
            for t in main_done:
                info = REST_INFO if t == "rest" else ROUTINES[t]
                text.append(f"{info['icon']} {info['label']}  ", style="green")
            text.append("\n\n")
        elif suggested_type == "rest":
            text.append(f"  Suggested: {REST_INFO['icon']} {REST_INFO['label']}", style=REST_INFO["color"])
            text.append("  [r] to log\n\n", style="dim italic")
        else:
            r = ROUTINES[suggested_type]
            text.append(f"  Suggested: {r['icon']} {r['label']}", style=r["color"])
            text.append(f"  [{DAY_ORDER.index(suggested_type) + 1}] to open\n\n", style="dim italic")

        text.append("  ─────────────────────────────────────────\n", style="dim")
        text.append("  Choose your day:\n\n", style="bold")

        for i, key in enumerate([k for k in DAY_ORDER if k != "presleep"], 1):
            r = ROUTINES[key]
            is_done = key in today_done
            is_suggested = suggested_type == key
            text.append(f"  [{i}] ", style=f"bold {r['color']}")
            text.append(f"{r['icon']} {r['label']}", style="bold green" if is_done else "bold")
            text.append(f"  {r['subtitle']}", style="dim")
            if is_done:
                text.append("  ✓", style="green")
            elif is_suggested:
                text.append("  ←", style=r["color"])
            text.append("\n")

        is_rest_done = "rest" in today_done
        is_rest_suggested = suggested_type == "rest"
        text.append(f"  [r] ", style=f"bold {REST_INFO['color']}")
        text.append(f"{REST_INFO['icon']} {REST_INFO['label']}", style="bold green" if is_rest_done else "bold")
        if is_rest_done:
            text.append("  ✓", style="green")
        elif is_rest_suggested:
            text.append("  ←", style=REST_INFO["color"])
        text.append("\n")

        ps_done = today_done & set(PRESLEEP_TYPES)
        text.append(f"\n  [n] ", style="bold #7a8bb8")
        text.append("🌙 Pre-Sleep Stretch", style="bold green" if ps_done else "bold")
        if ps_done:
            labels = "  ".join(f"✓ {ROUTINES[t]['label']}" for t in ps_done)
            text.append(f"  {labels}", style="green")
        else:
            text.append("  General · Splits · Upper Body", style="dim")
        text.append("\n")

        text.append("\n  ─────────────────────────────────────────\n", style="dim")
        text.append("  [c] Cycle   [s] Stats   [q] Quit\n\n", style="dim")

        text.append("  LAST 7 DAYS\n  ", style="dim")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            dk = d.isoformat()
            if dk in completed:
                text.append("██", style=day_color(completed[dk]))
            else:
                text.append("░░", style="#1e2128")
            text.append(" ")
        text.append("\n  ")
        for i in range(6, -1, -1):
            d = date.today() - timedelta(days=i)
            text.append(f"{d.strftime('%a')[:2]} ", style="dim")
        text.append("\n\n")

        self.query_one("#main-display").update(text)

    def action_open_climbing(self):
        self.app.push_screen(RoutineScreen("climbing"))

    def action_open_training_a(self):
        self.app.push_screen(RoutineScreen("training_a"))

    def action_open_training_b(self):
        self.app.push_screen(RoutineScreen("training_b"))

    def action_open_flex(self):
        self.app.push_screen(RoutineScreen("flex"))

    def action_open_recovery(self):
        self.app.push_screen(RoutineScreen("recovery"))

    def action_open_presleep(self):
        self.app.push_screen(PreSleepMenuScreen())

    def action_log_rest(self):
        today = today_key()
        if db.is_routine_completed(today, "rest"):
            db.remove_completed(today, "rest")
        else:
            db.set_completed(today, "rest")
        self.refresh_main()

    def action_open_cycle(self):
        self.app.push_screen(CycleScreen())

    def action_open_stats(self):
        self.app.push_screen(StatsScreen())
