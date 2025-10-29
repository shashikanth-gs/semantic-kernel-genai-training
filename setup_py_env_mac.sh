#!/usr/bin/env bash
set -e

echo "🧠 Bootstrapping local Python environment..."

# 1. Detect architecture
ARCH=$(uname -m)
if [[ "$ARCH" == "arm64" ]]; then
  BREW_PREFIX="/opt/homebrew"
else
  BREW_PREFIX="/usr/local"
fi

# 2. Try to find Python 3.x
PY_CMD=""
for cmd in python3.13 python3.12 python3.11 python3 python; do
  if command -v $cmd >/dev/null 2>&1; then
    PY_CMD=$(command -v $cmd)
    break
  fi
done

if [[ -z "$PY_CMD" ]]; then
  echo "⚠️  No Python found. Trying to install via Homebrew..."
  if command -v brew >/dev/null 2>&1; then
    brew install python@3.12
    PY_CMD="$BREW_PREFIX/bin/python3.12"
  else
    echo "❌  Homebrew not found. Please install Python manually."
    exit 1
  fi
fi

echo "✅ Using Python: $PY_CMD ($($PY_CMD --version))"

# 3. Create local virtual environment
if [[ ! -d ".venv" ]]; then
  echo "📦 Creating local virtual environment..."
  $PY_CMD -m venv .venv
fi

# 4. Activate environment (works for bash/zsh)
source .venv/bin/activate

# 5. Upgrade pip + install dependencies if requirements.txt exists
python -m pip install --upgrade pip >/dev/null
if [[ -f "requirements.txt" ]]; then
  echo "📚 Installing dependencies..."
  pip install -r requirements.txt
fi

echo "✅ Environment ready! Use:"
echo "   source .venv/bin/activate"
