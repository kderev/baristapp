# ==============================================================================
# Stage 1 — Build React/Vite frontend static assets (arch-independent, native build)
# ==============================================================================
FROM --platform=$BUILDPLATFORM node:22-alpine AS frontend-builder

WORKDIR /build/frontend

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/ ./
RUN npm run build

# ==============================================================================
# Stage 2 — Lightweight Python runtime (no Node.js in production, non-root)
# ==============================================================================
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    BARISTAPP_DATA_DIR=/app/data \
    BARISTAPP_STATIC_DIR=/app/static \
    PYTHONPATH=/app/backend

WORKDIR /app/backend

# Create non-root baristapp user (UID/GID 1000 for NAS / Raspberry Pi friendliness)
RUN groupadd --gid 1000 baristapp \
    && useradd --uid 1000 --gid 1000 --shell /usr/sbin/nologin --create-home baristapp

# Install backend package & runtime dependencies only
COPY backend/pyproject.toml ./
COPY backend/app ./app
RUN pip install --upgrade pip \
    && pip install .

# Copy migrations, entrypoint, and compiled SPA assets
COPY backend/alembic.ini ./alembic.ini
COPY backend/alembic ./alembic
COPY backend/docker-entrypoint.sh /usr/local/bin/baristapp-entrypoint.sh
COPY --from=frontend-builder /build/frontend/dist /app/static

RUN chmod +x /usr/local/bin/baristapp-entrypoint.sh \
    && mkdir -p /app/data/uploads /app/data/backups \
    && chown -R 1000:1000 /app/data

USER 1000:1000

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/v1/health', timeout=3)" || exit 1

ENTRYPOINT ["/usr/local/bin/baristapp-entrypoint.sh"]
