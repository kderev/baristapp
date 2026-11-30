#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ ! -x "$ROOT_DIR/backend/.venv/bin/uvicorn" ]; then
  echo "[baristapp] Error: backend/.venv is missing. Run 'cd backend && python3 -m venv .venv && .venv/bin/pip install -e \".[dev]\"' first." >&2
  exit 1
fi

if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
  echo "[baristapp] Error: frontend/node_modules is missing. Run 'cd frontend && npm ci' first." >&2
  exit 1
fi

echo "[baristapp] Preparing local development database..."
mkdir -p "$ROOT_DIR/data"
(
  cd "$ROOT_DIR/backend"
  BARISTAPP_DATA_DIR="$ROOT_DIR/data" .venv/bin/alembic upgrade head
)

echo "[baristapp] Starting backend (http://127.0.0.1:8080) and frontend (http://127.0.0.1:5173)..."
(
  cd "$ROOT_DIR/backend"
  exec env BARISTAPP_DATA_DIR="$ROOT_DIR/data" \
    BARISTAPP_CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173" \
    .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
) &
BACK_PID=$!

cleanup() {
  if kill -0 "$BACK_PID" 2>/dev/null; then
    pkill -TERM -P "$BACK_PID" 2>/dev/null || true
    kill -TERM "$BACK_PID" 2>/dev/null || true
    wait "$BACK_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

cd "$ROOT_DIR/frontend"
npm run dev
