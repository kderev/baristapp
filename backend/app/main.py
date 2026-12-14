"""BaristApp FastAPI application entry point, security headers, and SPA static serving."""

from __future__ import annotations

import asyncio
import contextlib
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.database import get_db_manager
from app.services.backups import maybe_run_daily_backup

logger = logging.getLogger("baristapp.main")


async def _backup_scheduler_loop(settings: Settings) -> None:
    """Check once per hour whether a daily SQLite WAL backup is due."""
    # Small startup delay so Alembic & initial healthcheck finish cleanly
    await asyncio.sleep(30)
    while True:
        try:
            await asyncio.to_thread(maybe_run_daily_backup, settings)
        except Exception:
            logger.exception("Scheduled automatic backup failed")
        await asyncio.sleep(3600)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    settings.ensure_directories()
    settings.resolve_secret_key()
    get_db_manager()

    backup_task: asyncio.Task[None] | None = None
    if settings.auto_backup_enabled and settings.environment != "test":
        backup_task = asyncio.create_task(_backup_scheduler_loop(settings))

    try:
        yield
    finally:
        if backup_task is not None:
            backup_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await backup_task


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()

    app = FastAPI(
        title="BaristApp API",
        version=active_settings.app_version,
        description="API personnelle de suivi café de spécialité — BaristApp.",
        lifespan=lifespan,
    )

    if active_settings.cors_origin_list:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=active_settings.cors_origin_list,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Content-Type", "X-CSRF-Token"],
        )

    @app.middleware("http")
    async def security_headers_middleware(request: Request, call_next) -> Response:
        response: Response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "geolocation=(), microphone=(), payment=()",
        )
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; "
            "img-src 'self' data: blob:; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "script-src 'self'; "
            "font-src 'self' data: https://fonts.gstatic.com; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "frame-ancestors 'none'",
        )
        if active_settings.cookie_secure:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        return response

    app.include_router(api_router)

    # Serve compiled React SPA in single-container production when static_dir exists
    static_dir = active_settings.static_dir
    if static_dir and Path(static_dir).is_dir():
        static_root = Path(static_dir).resolve()
        assets_dir = static_root / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

        _no_cache_files = {"sw.js", "index.html", "manifest.webmanifest"}

        @app.get("/{full_path:path}", include_in_schema=False)
        def serve_spa(full_path: str) -> FileResponse:
            if full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="Not found.")
            candidate = (static_root / full_path).resolve()
            if full_path and candidate.is_relative_to(static_root) and candidate.is_file():
                resp = FileResponse(candidate)
                if candidate.name in _no_cache_files:
                    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
                return resp
            index_file = static_root / "index.html"
            if not index_file.is_file():
                raise HTTPException(status_code=404, detail="Frontend bundle not built.")
            resp = FileResponse(index_file)
            resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            return resp

    return app


app = create_app()
