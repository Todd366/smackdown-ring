#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . ".venv/bin/activate"
fi
python -m py_compile ring_core/*.py app.py relay_cli.py test_smackdown_ring.py test_extensions.py ops/export_bundle.py
python -m unittest discover -v
echo "VERIFY_RING_OK"
