#!/bin/bash
# TerminalRehab — install script for Omarchy
# Run: chmod +x install.sh && ./install.sh

set -e

INSTALL_DIR="$HOME/.local/share/terminalrehab"
BIN_DIR="$HOME/.local/bin"

echo ""
echo "  ⛰  TerminalRehab — climbing prehab & strength"
echo "  Installing..."
echo ""

# Set up a venv with textual.
# A system Python upgrade (e.g. 3.13 -> 3.14) leaves the venv's bin/python3
# symlink working but orphans its site-packages (lib/python3.13/ no longer
# matches the interpreter), breaking every import including pip's. The only
# fix is a rebuild, so compare versions and wipe on mismatch.
VENV_DIR="$INSTALL_DIR/.venv"
if [ -d "$VENV_DIR" ]; then
    VENV_PY=$(sed -n 's/^version *= *\([0-9]*\.[0-9]*\).*/\1/p' "$VENV_DIR/pyvenv.cfg" 2>/dev/null)
    SYS_PY=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')
    if [ "$VENV_PY" != "$SYS_PY" ]; then
        echo "  → Venv built for Python $VENV_PY, system now has $SYS_PY — rebuilding..."
        rm -rf "$VENV_DIR"
    fi
fi
if [ ! -f "$VENV_DIR/bin/python3" ]; then
    echo "  → Creating venv..."
    python3 -m venv "$VENV_DIR"
fi
if ! "$VENV_DIR/bin/python3" -c "import textual" 2>/dev/null; then
    echo "  → Installing textual..."
    "$VENV_DIR/bin/pip" install textual -q
fi

# Create install directory
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# Copy files
cp *.py "$INSTALL_DIR/"
cp -r screens "$INSTALL_DIR/"
cp -r data "$INSTALL_DIR/"

# Create launcher script
cat > "$BIN_DIR/terminalrehab" << 'LAUNCHER'
#!/bin/bash
cd "$HOME/.local/share/terminalrehab"
exec "$HOME/.local/share/terminalrehab/.venv/bin/python3" terminalrehab.py "$@"
LAUNCHER
chmod +x "$BIN_DIR/terminalrehab"

# Ensure ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo ""
    echo "  ⚠  Add ~/.local/bin to your PATH if not already:"
    echo "     export PATH=\"\$HOME/.local/bin:\$PATH\""
    echo "     (add to your .bashrc or .zshrc)"
    echo ""
fi

echo "  ✓ Installed to $INSTALL_DIR"
echo "  ✓ Launcher at $BIN_DIR/terminalrehab"
echo ""
echo "  Run with:  terminalrehab"
echo ""
echo "  ── Hyprland keybind (optional) ──"
echo "  Add to ~/.config/hypr/hyprland.conf:"
echo ""
echo "    bind = \$mainMod SHIFT, S, exec, alacritty -e terminalrehab"
echo ""
echo "  Then Super+Shift+S opens TerminalRehab in a new terminal."
echo ""
echo "  Done! 🧗"
echo ""
