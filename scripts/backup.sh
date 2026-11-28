#!/usr/bin/env bash
set -euo pipefail

# Safe online SQLite WAL + uploads backup script for BaristApp
DATA_DIR="${1:-./data}"
BACKUP_DIR="${2:-./backups}"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
STAGING_DIR="$(mktemp -d)"

trap 'rm -rf "$STAGING_DIR"' EXIT

if [ ! -f "$DATA_DIR/baristapp.db" ]; then
  echo "Error: $DATA_DIR/baristapp.db not found." >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"

echo "[baristapp] Creating consistent SQLite online backup..."
python3 - "$DATA_DIR/baristapp.db" "$STAGING_DIR/baristapp.db" <<'PY'
import sqlite3, sys
src = sqlite3.connect(sys.argv[1])
dst = sqlite3.connect(sys.argv[2])
with dst:
    src.backup(dst)
dst.close()
src.close()
PY

if [ -d "$DATA_DIR/uploads" ]; then
  cp -a "$DATA_DIR/uploads" "$STAGING_DIR/uploads"
fi

ARCHIVE="$BACKUP_DIR/baristapp_backup_${TIMESTAMP}.tar.gz"
tar -czf "$ARCHIVE" -C "$STAGING_DIR" .
echo "[baristapp] Backup created: $ARCHIVE"
