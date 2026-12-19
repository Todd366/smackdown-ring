#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TARGET_DIR="${1:-$HOME/smackdown-ring}"
TARGET_DIR="$(mkdir -p "$TARGET_DIR" && cd "$TARGET_DIR" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="${TARGET_DIR}-backup-v3-${STAMP}"

if [ "$SOURCE_DIR" = "$TARGET_DIR" ]; then
  echo "Run this script from the extracted release folder and pass the existing install path." >&2
  exit 2
fi

if [ ! -f "$TARGET_DIR/app.py" ]; then
  echo "Existing Smackdown Ring installation not found at: $TARGET_DIR" >&2
  exit 2
fi

mkdir -p "$BACKUP"
# Back up the complete installation, including persistent state, before replacing code.
cp -a "$TARGET_DIR/." "$BACKUP/"

# Replace application code and documentation only. Existing runtime state, uploads,
# project workspaces, backups, .env, and virtual environment are left in place.
for item in app.py relay_cli.py ring_core ops docs README.md requirements.txt; do
  if [ -e "$SOURCE_DIR/$item" ]; then
    rm -rf "$TARGET_DIR/$item"
    cp -a "$SOURCE_DIR/$item" "$TARGET_DIR/$item"
  fi
done
find "$TARGET_DIR" -type d -name __pycache__ -prune -exec rm -rf {} +
find "$TARGET_DIR" -type f -name '*.pyc' -delete

printf 'Upgrade files installed.\nBackup: %s\nTarget: %s\n' "$BACKUP" "$TARGET_DIR"
printf 'Next: cd %q && bash ops/verify_ring.sh\n' "$TARGET_DIR"
