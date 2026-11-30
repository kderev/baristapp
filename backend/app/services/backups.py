"""Online SQLite WAL backup service with automatic rotation."""

from __future__ import annotations

import contextlib
import logging
import os
import re
import sqlite3
import tarfile
import tempfile
import threading
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.core.config import Settings

logger = logging.getLogger("baristapp.backups")

BACKUP_FILENAME_RE = re.compile(r"^baristapp_backup_\d{8}_\d{6}\.tar\.gz\Z")
_BACKUP_LOCK = threading.Lock()


@dataclass(frozen=True)
class BackupFileInfo:
    filename: str
    size_bytes: int
    created_at: datetime


def _resolve_sqlite_path(settings: Settings) -> Path | None:
    url = settings.resolved_database_url
    if url.startswith("sqlite:///"):
        raw = url.removeprefix("sqlite:///")
        if raw == ":memory:":
            return None
        return Path(raw)
    return None


def list_backups(settings: Settings) -> list[BackupFileInfo]:
    settings.ensure_directories()
    items: list[BackupFileInfo] = []
    for entry in settings.backups_dir.iterdir():
        if entry.is_file() and BACKUP_FILENAME_RE.match(entry.name):
            try:
                stat = entry.stat()
            except FileNotFoundError:
                continue
            items.append(
                BackupFileInfo(
                    filename=entry.name,
                    size_bytes=stat.st_size,
                    created_at=datetime.fromtimestamp(stat.st_mtime, tz=UTC),
                )
            )
    items.sort(key=lambda b: b.created_at, reverse=True)
    return items


def rotate_backups(settings: Settings) -> int:
    """Keep only the newest `backup_retention_count` archives."""
    existing = list_backups(settings)
    removed = 0
    for stale in existing[settings.backup_retention_count :]:
        try:
            (settings.backups_dir / stale.filename).unlink(missing_ok=True)
            removed += 1
        except OSError:
            logger.warning("Could not remove stale backup %s", stale.filename)
    return removed


def _add_uploads_resilient(tar: tarfile.TarFile, uploads_dir: Path) -> None:
    """Archive uploads directory while tolerating files deleted concurrently."""
    if not uploads_dir.exists():
        return
    for root, _dirs, files in os.walk(uploads_dir):
        root_path = Path(root)
        for name in files:
            file_path = root_path / name
            rel = file_path.relative_to(uploads_dir)
            try:
                tar.add(file_path, arcname=str(Path("uploads") / rel))
            except FileNotFoundError:
                continue


def create_online_backup(settings: Settings) -> BackupFileInfo:
    """Create a consistent SQLite WAL online backup + uploads archive."""
    with _BACKUP_LOCK:
        settings.ensure_directories()
        db_path = _resolve_sqlite_path(settings)
        if db_path is None or not db_path.exists():
            raise FileNotFoundError("SQLite database file not found for backup.")

        now = datetime.now(UTC)
        filename = f"baristapp_backup_{now.strftime('%Y%m%d_%H%M%S')}.tar.gz"
        target_path = settings.backups_dir / filename

        # Avoid filename collision if triggered multiple times in the same second
        while target_path.exists():
            now = now + timedelta(seconds=1)
            filename = f"baristapp_backup_{now.strftime('%Y%m%d_%H%M%S')}.tar.gz"
            target_path = settings.backups_dir / filename

        # Stage inside backups_dir so os.replace() stays atomic on the same mount (no EXDEV in Docker)
        with tempfile.TemporaryDirectory(
            prefix=".tmp_bkp_", dir=settings.backups_dir
        ) as tmp_dir:
            tmp_db = Path(tmp_dir) / "baristapp.db"
            src_conn = sqlite3.connect(str(db_path), timeout=30.0)
            dst_conn = sqlite3.connect(str(tmp_db))
            try:
                src_conn.backup(dst_conn)
            finally:
                dst_conn.close()
                src_conn.close()

            tmp_archive = Path(tmp_dir) / filename
            with tarfile.open(tmp_archive, "w:gz") as tar:
                tar.add(tmp_db, arcname="baristapp.db")
                _add_uploads_resilient(tar, settings.uploads_dir)

            with contextlib.suppress(OSError):
                tmp_archive.chmod(0o600)

            tmp_archive.replace(target_path)

        rotate_backups(settings)
        stat = target_path.stat()
        logger.info("Created BaristApp backup %s (%d bytes)", filename, stat.st_size)
        return BackupFileInfo(
            filename=filename,
            size_bytes=stat.st_size,
            created_at=datetime.fromtimestamp(stat.st_mtime, tz=UTC),
        )


def maybe_run_daily_backup(settings: Settings) -> BackupFileInfo | None:
    """Run an automatic backup if none exists in the last 24 hours."""
    if not settings.auto_backup_enabled:
        return None
    db_path = _resolve_sqlite_path(settings)
    if db_path is None or not db_path.exists():
        return None
    existing = list_backups(settings)
    if existing:
        age = datetime.now(UTC) - existing[0].created_at
        if age < timedelta(hours=24):
            return None
    return create_online_backup(settings)
