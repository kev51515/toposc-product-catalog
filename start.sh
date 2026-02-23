#!/bin/bash
# Topo S.C. Knowledge Base - Start Script
# Runs Flask backend (serves API + built frontend)

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Set up virtual environment if needed
if [ ! -d .venv ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

echo "Activating virtual environment..."
source .venv/bin/activate

# Install Python dependencies
pip install -q -r requirements.txt

# Initialize DB if missing
if [ ! -f data/toposc.db ]; then
    echo "Initializing SQLite database..."
    python3 backend/init_db.py
fi

# Build frontend if dist missing
if [ ! -d frontend/dist ]; then
    echo "Building frontend..."
    cd frontend && npm install && npx vite build && cd ..
fi

# Download product images if not cached yet
if [ ! -d data/images ] || [ $(ls data/images 2>/dev/null | wc -l) -lt 10 ]; then
    echo "Downloading product images (first run)..."
    python3 backend/download_images.py
fi

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  Topo S.C. 元裝企業 - Product Knowledge Base  ║"
echo "║  Backend: Flask + SQLite                     ║"
echo "║  Frontend: Vite + React (pre-built)          ║"
echo "║  URL: http://localhost:8765                  ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

python3 backend/app.py
