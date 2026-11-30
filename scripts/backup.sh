#!/usr/bin/env bash
set -euo pipefail
umask 077

# Safe online SQLite WAL + uploads backup script for BaristApp
DATA_DIR="${1:-./data}"
BACKUP_DIR="${2:-./backups}"
TIMESTAMP="$(date -u +%Y%m%d_%H%M%SZ)"
STAGING_DIR="$(mktemp -d)"
TMP_ARCHIVE=""

cleanup() {
  rm -rf "$STAGING_DIR"
  if [ -n "$TMP_ARCHIVE" ] && [ -f "$TMP_ARCHIVE" ]; then
    rm -f "$TMP_ARCHIVE"
  fi
}
trap cleanup EXIT

if [ ! -f "$DATA_DIR/baristapp.db" ]; then
  echo "Error: $DATA_DIR/baristapp.db not found." >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"

echo "[baristapp] Creating consistent SQLite online backup..."
python3 - "$DATA_DIR/baristapp.db" "$STAGING_DIR/baristapp.db" <<'PY'
import sqlite3, sys
src = sqlite3.connect(sys.argv[1], timeout=30.0)
dst = sqlite3.connect(sys.argv[2], timeout=30.0)
try:
    with dst:
        src.backup(dst)
finally:
    dst.close()
    src.close()
PY

TAR_ITEMS=("baristapp.db")
if [ -d "$DATA_DIR/uploads" ]; then
  cp -a "$DATA_DIR/uploads" "$STAGING_DIR/uploads"
  TAR_ITEMS+=("uploads")
fi

ARCHIVE="$BACKUP_DIR/baristapp_backup_${TIMESTAMP}.tar.gz"
TMP_ARCHIVE="$(mktemp "$BACKUP_DIR/.baristapp_backup_${TIMESTAMP}.XXXXXX.tar.gz")"
tar -czf "$TMP_ARCHIVE" -C "$STAGING_DIR" "${TAR_ITEMS[@]}"
chmod 600 "$TMP_ARCHIVE"
mv "$TMP_ARCHIVE" "$ARCHIVE"
TMP_ARCHIVE=""
echo "[baristapp] Backup created: $ARCHIVE"
