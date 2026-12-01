#!/usr/bin/env bash
# ─── Curio Django Backend Dev Server Launcher ─────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${BACKEND_DIR}"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment in .venv..."
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
fi

echo "Starting Curio Django ASGI Server via Uvicorn..."
exec .venv/bin/uvicorn config.asgi:application --host 0.0.0.0 --port "${PORT:-3000}" --reload

