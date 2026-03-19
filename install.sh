#!/bin/bash
# SEND IT — install script for Omarchy
# Run: chmod +x install.sh && ./install.sh

set -e

INSTALL_DIR="$HOME/.local/share/sendit"
BIN_DIR="$HOME/.local/bin"

echo ""
echo "  ⛰  SEND IT — climbing prehab & strength"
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
cp sendit.py "$INSTALL_DIR/"
cp db.py "$INSTALL_DIR/"
cp routines.py "$INSTALL_DIR/"
cp exercise_how.py "$INSTALL_DIR/"

# Create launcher script
cat > "$BIN_DIR/sendit" << 'LAUNCHER'
#!/bin/bash
cd "$HOME/.local/share/sendit"
exec "$HOME/.local/share/sendit/.venv/bin/python3" sendit.py "$@"
LAUNCHER
chmod +x "$BIN_DIR/sendit"

# Ensure ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo ""
    echo "  ⚠  Add ~/.local/bin to your PATH if not already:"
    echo "     export PATH=\"\$HOME/.local/bin:\$PATH\""
    echo "     (add to your .bashrc or .zshrc)"
    echo ""
fi

echo "  ✓ Installed to $INSTALL_DIR"
echo "  ✓ Launcher at $BIN_DIR/sendit"
echo ""
echo "  Run with:  sendit"
echo ""
echo "  ── Hyprland keybind (optional) ──"
echo "  Add to ~/.config/hypr/hyprland.conf:"
echo ""
echo "    bind = \$mainMod SHIFT, S, exec, alacritty -e sendit"
echo ""
echo "  Then Super+Shift+S opens SEND IT in a new terminal."
echo ""
echo "  Done! 🧗"
echo ""
