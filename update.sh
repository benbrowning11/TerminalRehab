#!/bin/bash
# TerminalRehab — update script
# Run from the repo: ./update.sh

set -e

INSTALL_DIR="$HOME/.local/share/terminalrehab"

echo ""
echo "  ⛰  TerminalRehab — updating..."
echo ""

if [ ! -d "$INSTALL_DIR" ]; then
    echo "  ✗ Not installed. Run install.sh first."
    exit 1
fi

cp *.py "$INSTALL_DIR/"
cp -r screens "$INSTALL_DIR/"
cp -r data "$INSTALL_DIR/"

rm -f "$INSTALL_DIR/.cache/routines.pkl"

echo "  ✓ Updated. Run with: terminalrehab"
echo ""
