#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . ".venv/bin/activate"
fi
export RING_HOST="${RING_HOST:-127.0.0.1}"
export RING_PORT="${RING_PORT:-8000}"
exec python app.py
