#!/usr/bin/env sh
set -eu

DATA_DIR="${BARISTAPP_DATA_DIR:-/app/data}"
if [ ! -d "$DATA_DIR" ] || [ ! -w "$DATA_DIR" ]; then
  echo "[baristapp] ERROR: Data directory '$DATA_DIR' is not writable by UID $(id -u):$(id -g)." >&2
  echo "[baristapp] Fix host permissions (e.g. 'chown -R 1000:1000 ./data') or set BARISTAPP_UID/BARISTAPP_GID." >&2
  exit 1
fi

echo "[baristapp] Running Alembic database migrations..."
alembic -c /app/backend/alembic.ini upgrade head

echo "[baristapp] Starting BaristApp server on port 8080..."
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8080 \
  --proxy-headers \
  --forwarded-allow-ips="${BARISTAPP_FORWARDED_ALLOW_IPS:-127.0.0.1}"
