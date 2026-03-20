#!/usr/bin/env python3
"""
TerminalRehab — climbing prehab & strength tracker
A keyboard-driven TUI for Omarchy / Hyprland
"""

from textual.app import App

from screens.main import MainScreen


class TerminalRehab(App):
    TITLE = "TerminalRehab"
    SUB_TITLE = "climbing prehab & strength"
    CSS = """
    Screen {
        background: #0f1115;
    }
    Header {
        background: #181b21;
        color: #c4895a;
    }
    Footer {
        background: #181b21;
    }
    VerticalScroll {
        background: #0f1115;
    }
    Static {
        background: #0f1115;
    }
    #routine-body {
        height: 1fr;
        width: 100%;
    }
    #routine-left {
        width: 1fr;
        height: 100%;
        background: #0f1115;
    }
    #routine-right {
        width: 44;
        height: 100%;
        background: #0d0f13;
        border-left: solid #1e2128;
        display: none;
    }
    """

    def on_mount(self):
        self.push_screen(MainScreen())


def main():
    import traceback
    from pathlib import Path
    try:
        app = TerminalRehab()
        app.run()
    except Exception:
        log_path = Path.home() / ".local" / "share" / "terminalrehab" / "crash.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a") as f:
            from datetime import datetime
            f.write(f"\n--- {datetime.now().isoformat()} ---\n")
            traceback.print_exc(file=f)
        print(f"TerminalRehab crashed. Log saved to {log_path}")
        raise


if __name__ == "__main__":
    main()
