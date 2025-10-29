#!/usr/bin/env bash

# Quick activation script for the virtual environment
# Usage: source activate.sh  (or . activate.sh)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
    echo "✅ Virtual environment activated"
    echo "💡 Python: $(which python)"
    echo "💡 Version: $(python --version)"
else
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Please run setup first:"
    echo "  ./setup.sh"
fi
