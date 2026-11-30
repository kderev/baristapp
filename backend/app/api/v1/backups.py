"""Admin-only automated and on-demand SQLite WAL backup management endpoints."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.models.user import User
from app.services.backups import (
    BACKUP_FILENAME_RE,
    create_online_backup,
    list_backups,
)

router = APIRouter(prefix="/backups", tags=["backups"])


def _require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator role required to manage instance backups.",
        )
    return user


class BackupItemResponse(BaseModel):
    filename: str
    size_bytes: int
    created_at: datetime


class BackupListResponse(BaseModel):
    auto_backup_enabled: bool
    retention_count: int
    backups: list[BackupItemResponse]


@router.get("", response_model=BackupListResponse)
def get_backups(
    _admin: User = Depends(_require_admin),
    settings: Settings = Depends(get_settings),
) -> BackupListResponse:
    items = list_backups(settings)
    return BackupListResponse(
        auto_backup_enabled=settings.auto_backup_enabled,
        retention_count=settings.backup_retention_count,
        backups=[
            BackupItemResponse(
                filename=b.filename,
                size_bytes=b.size_bytes,
                created_at=b.created_at,
            )
            for b in items
        ],
    )


@router.post("/run", response_model=BackupItemResponse, status_code=status.HTTP_201_CREATED)
def run_backup_now(
    _admin: User = Depends(_require_admin),
    settings: Settings = Depends(get_settings),
) -> BackupItemResponse:
    try:
        item = create_online_backup(settings)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return BackupItemResponse(
        filename=item.filename,
        size_bytes=item.size_bytes,
        created_at=item.created_at,
    )


@router.get("/{filename}/download")
def download_backup(
    filename: str,
    _admin: User = Depends(_require_admin),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    if not BACKUP_FILENAME_RE.match(filename):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid backup filename.")
    base_dir = settings.backups_dir.resolve()
    target = (base_dir / filename).resolve()
    if not target.is_relative_to(base_dir) or not target.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Backup not found.")
    return FileResponse(
        path=target,
        media_type="application/gzip",
        filename=filename,
    )


@router.delete("/{filename}", status_code=status.HTTP_204_NO_CONTENT)
def delete_backup(
    filename: str,
    _admin: User = Depends(_require_admin),
    settings: Settings = Depends(get_settings),
) -> Response:
    if not BACKUP_FILENAME_RE.match(filename):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid backup filename.")
    base_dir = settings.backups_dir.resolve()
    target = (base_dir / filename).resolve()
    if not target.is_relative_to(base_dir) or not target.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Backup not found.")
    target.unlink()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
