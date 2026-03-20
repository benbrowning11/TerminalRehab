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

# Set up a venv with textual
VENV_DIR="$INSTALL_DIR/.venv"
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
cp terminalrehab.py "$INSTALL_DIR/"
cp db.py "$INSTALL_DIR/"
cp routines.py "$INSTALL_DIR/"
cp exercise_how.py "$INSTALL_DIR/"
cp helpers.py "$INSTALL_DIR/"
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
