"""Online SQLite WAL backup service with automatic rotation."""

from __future__ import annotations

import logging
import re
import sqlite3
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.core.config import Settings

logger = logging.getLogger("baristapp.backups")

BACKUP_FILENAME_RE = re.compile(r"^baristapp_backup_\d{8}_\d{6}\.tar\.gz$")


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
            stat = entry.stat()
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


def create_online_backup(settings: Settings) -> BackupFileInfo:
    """Create a consistent SQLite WAL online backup + uploads archive."""
    settings.ensure_directories()
    db_path = _resolve_sqlite_path(settings)
    if db_path is None or not db_path.exists():
        raise FileNotFoundError("SQLite database file not found for backup.")

    now = datetime.now(UTC)
    filename = f"baristapp_backup_{now.strftime('%Y%m%d_%H%M%S')}.tar.gz"
    target_path = settings.backups_dir / filename

    # Avoid filename collision if triggered twice in the same second
    if target_path.exists():
        now = now + timedelta(seconds=1)
        filename = f"baristapp_backup_{now.strftime('%Y%m%d_%H%M%S')}.tar.gz"
        target_path = settings.backups_dir / filename

    with tempfile.TemporaryDirectory(prefix="baristapp_bkp_") as tmp_dir:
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
            if settings.uploads_dir.exists():
                tar.add(settings.uploads_dir, arcname="uploads")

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
