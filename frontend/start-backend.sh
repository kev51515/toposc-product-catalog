#!/bin/bash
# Start Flask backend for dev mode
SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SCRIPT_DIR"

# Set up venv if needed
if [ ! -d .venv ]; then
  echo "[backend] Creating virtual environment..."
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r requirements.txt

# Init DB if missing
if [ ! -f data/toposc.db ]; then
  echo "[backend] Initializing database..."
  python3 backend/init_db.py
fi

# Download images if not cached
if [ ! -d data/images ] || [ $(ls data/images 2>/dev/null | wc -l) -lt 10 ]; then
  echo "[backend] Downloading product images..."
  python3 download_images.py
fi

echo "[backend] Starting Flask on http://localhost:8765"
python3 backend/app.py
