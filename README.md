# TerminalRehab

Climbing prehab & strength tracker. A keyboard-driven TUI built for Omarchy.

## Install

```bash
git clone <your-repo> terminalrehab
cd terminalrehab
chmod +x install.sh
./install.sh
```

Or just run directly:
```bash
pip install textual --break-system-packages
python3 terminalrehab.py
```

## Usage

```
terminalrehab
```

### Main screen
- `1` — Climbing day (pre-session prehab)
- `2` — Training A (upper body, shoulder, wrist)
- `3` — Training B (lower/core + elbow rehab)
- `4` — Flex Day (full body stretch + splits)
- `5` — Recovery (light mobility)
- `r` — Log a rest day
- `c` — Cycle view (rolling schedule)
- `y` — Calendar (GitHub-style)
- `q` — Quit

### Inside a routine
- `j`/`k` — Move down/up
- `space` — Toggle exercise complete
- `i` — Show "Why this matters" for current exercise
- `d` — Mark day as complete
- `escape` — Back

### Calendar
- `h`/`l` — Previous/next year
- `escape` — Back

## Hyprland keybind

Add to `~/.config/hypr/hyprland.conf`:

```conf
bind = $mainMod SHIFT, S, exec, alacritty -e terminalrehab
```

Then `Super+Shift+S` opens TerminalRehab.

## Data

Stored locally in `~/.local/share/terminalrehab/terminalrehab.db` (SQLite).
No accounts, no servers, no sync — your data stays on your machine.

## Adding a new day type

Edit `routines.py` and add a new entry to the `ROUTINES` dict.
Follow the same shape as existing ones. Update `DAY_ORDER` and `CYCLE` if needed.

## Files

```
terminalrehab.py  — Main TUI app (Textual)
routines.py       — All exercise data and weekly schedule
db.py             — SQLite storage layer
install.sh        — Installer for Omarchy
```
