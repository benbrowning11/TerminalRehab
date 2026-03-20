from datetime import date, timedelta

from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Header, Footer, Static
from textual.screen import Screen
from textual.reactive import reactive
from rich.text import Text

import db
from routines import ROUTINES, REST_INFO, DAY_ORDER
from helpers import today_key, day_color


class StatsScreen(Screen):
    BINDINGS = [
        Binding("h", "prev_year", "← Year"),
        Binding("l", "next_year", "Year →"),
    ]

    year = reactive(date.today().year)

    def compose(self):
        yield Header(show_clock=False)
        yield VerticalScroll(
            Static(id="stats-summary"),
            Static(id="cal-display"),
            Static(id="cal-legend"),
            Static(id="cal-monthly"),
            can_focus=False,
        )
        yield Footer()

    def on_mount(self):
        self.refresh_all()

    def on_key(self, event) -> None:
        if event.key in ("escape", "q"):
            self.app.pop_screen()

    def watch_year(self, value):
        self.refresh_all()

    def action_prev_year(self):
        self.year -= 1

    def action_next_year(self):
        self.year += 1

    def refresh_all(self):
        self._refresh_stats()
        self._refresh_calendar()

    def _refresh_stats(self):
        streak = db.get_streak()
        best = db.get_best_streak()
        total = db.get_total()
        today = date.today()
        counts = db.get_type_counts()

        this_year = sum(
            1 for d in db.get_completed_days()
            if d.startswith(str(today.year))
        )
        this_month = sum(
            1 for d in db.get_completed_days()
            if d.startswith(today.strftime("%Y-%m"))
        )

        t = Text("\n")
        t.append("  STATS\n", style="bold")
        t.append("  ─────────────────────────────────────────\n", style="dim")
        t.append("  Streak  ", style="dim")
        t.append(f"{streak:>4}", style="bold green" if streak > 0 else "bold")
        t.append(" days    Best  ", style="dim")
        t.append(f"{best:>4}", style="bold #c4895a")
        t.append(" days\n", style="dim")
        t.append("  Total   ", style="dim")
        t.append(f"{total:>4}", style="bold")
        t.append("         Year  ", style="dim")
        t.append(f"{this_year:>4}", style="bold")
        t.append("    Month  ", style="dim")
        t.append(f"{this_month:>4}", style="bold")
        t.append("\n\n  BY TYPE\n", style="dim")

        all_types = [(k, ROUTINES[k]) for k in DAY_ORDER] + [("rest", REST_INFO)]
        for key, info in all_types:
            count = counts.get(key, 0)
            t.append(f"  {info['icon']} {info['label']:<22}", style=info["color"])
            t.append(f"{count:>4}\n", style="bold" if count > 0 else "dim")

        t.append("\n")
        self.query_one("#stats-summary").update(t)

    def _refresh_calendar(self):
        year_data = db.get_year_data(self.year)
        today_str = today_key()

        months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        grid = Text()
        grid.append(f"  ◂  {self.year}  ▸  ", style="bold")
        grid.append("(h/l)\n\n", style="dim")

        d = date(self.year, 1, 1)
        while d.weekday() != 0:
            d -= timedelta(days=1)

        end = date(self.year, 12, 31)
        weeks = []
        while d <= end or len(weeks) < 52:
            week = [d + timedelta(days=i) for i in range(7)]
            d = week[-1] + timedelta(days=1)
            weeks.append(week)
            if weeks[-1][-1] > end and len(weeks) >= 52:
                break

        # Month label row
        label_arr = [" "] * (len(weeks) * 2)
        for wi, week in enumerate(weeks):
            for day in week:
                if day.year == self.year and day.day == 1:
                    name = months[day.month - 1]
                    for ci, ch in enumerate(name):
                        if wi * 2 + ci < len(label_arr):
                            label_arr[wi * 2 + ci] = ch
                    break
        grid.append("     ", style="dim")
        grid.append("".join(label_arr) + "\n", style="dim")

        for row_idx, label in enumerate(["Mo","Tu","We","Th","Fr","Sa","Su"]):
            grid.append(f"  {label} ", style="dim")
            for week in weeks:
                day = week[row_idx]
                dk = day.isoformat()
                if day.year != self.year:
                    grid.append("  ")
                elif dk in year_data:
                    color = day_color(year_data[dk])
                    style = f"bold {color} underline" if dk == today_str else color
                    grid.append("██", style=style)
                elif dk == today_str:
                    grid.append("▒▒", style="bold white")
                elif day > date.today():
                    grid.append("░░", style="#333333")
                else:
                    grid.append("░░", style="#1e2128")
            grid.append("\n")

        self.query_one("#cal-display").update(grid)

        legend = Text("\n  ")
        legend.append("░░", style="#1e2128")
        legend.append(" Empty  ")
        for key in DAY_ORDER:
            r = ROUTINES[key]
            legend.append("██", style=r["color"])
            legend.append(f" {r['label']}  ")
        legend.append("██", style=REST_INFO["color"])
        legend.append(f" {REST_INFO['label']}  ")
        legend.append("▒▒", style="white")
        legend.append(" Today")
        self.query_one("#cal-legend").update(legend)

        monthly = Text("\n")
        for mi, m in enumerate(months):
            count = sum(1 for dk in year_data if dk.startswith(f"{self.year}-{mi+1:02d}"))
            style = "bold green" if count > 0 else "dim"
            monthly.append(f"  {m}  ", style="dim")
            monthly.append(f"{count:<3}", style=style)
            if (mi + 1) % 4 == 0:
                monthly.append("\n")
        monthly.append("\n")
        self.query_one("#cal-monthly").update(monthly)
