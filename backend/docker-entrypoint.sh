#!/usr/bin/env sh
set -eu

echo "[baristapp] Running Alembic database migrations..."
alembic -c /app/backend/alembic.ini upgrade head

echo "[baristapp] Starting BaristApp server on port 8080..."
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8080 \
  --proxy-headers \
  --forwarded-allow-ips="${BARISTAPP_FORWARDED_ALLOW_IPS:-127.0.0.1}"
