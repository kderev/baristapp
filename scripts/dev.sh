#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[baristapp] Preparing local development database..."
mkdir -p "$ROOT_DIR/data"
(
  cd "$ROOT_DIR/backend"
  BARISTAPP_DATA_DIR="$ROOT_DIR/data" .venv/bin/alembic upgrade head
)

echo "[baristapp] Starting backend (http://127.0.0.1:8080) and frontend (http://127.0.0.1:5173)..."
(
  cd "$ROOT_DIR/backend"
  BARISTAPP_DATA_DIR="$ROOT_DIR/data" \
  BARISTAPP_CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173" \
  .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
) &
BACK_PID=$!

trap 'kill "$BACK_PID" 2>/dev/null || true' EXIT INT TERM

cd "$ROOT_DIR/frontend"
npm run dev
