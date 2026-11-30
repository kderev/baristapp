"""Owner-scoped secure image upload and retrieval endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.uploads import delete_upload_file, process_and_save_image, resolve_upload_path
from app.models.upload import UploadedFile
from app.models.user import User

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    file_id, relative_path, mime_type, size_bytes = await process_and_save_image(
        file, settings, user.id
    )
    record = UploadedFile(
        id=file_id,
        user_id=user.id,
        relative_path=relative_path,
        mime_type=mime_type,
        size_bytes=size_bytes,
    )
    db.add(record)
    db.commit()
    return {
        "id": file_id,
        "url": f"/api/v1/uploads/{file_id}",
        "mime_type": mime_type,
        "size_bytes": size_bytes,
    }


@router.get("/{file_id}")
def get_uploaded_image(
    file_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    record = db.scalar(
        select(UploadedFile).where(UploadedFile.id == file_id, UploadedFile.user_id == user.id)
    )
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found.")

    file_path = resolve_upload_path(settings, record.relative_path)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image file missing.")

    return FileResponse(
        path=file_path,
        media_type=record.mime_type,
        headers={"Cache-Control": "private, max-age=86400"},
    )


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_uploaded_image(
    file_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    record = db.scalar(
        select(UploadedFile).where(UploadedFile.id == file_id, UploadedFile.user_id == user.id)
    )
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found.")

    from sqlalchemy import update

    from app.models.coffee import Coffee
    from app.models.equipment import Grinder, Machine
    from app.models.extraction import Extraction

    for model in (Coffee, Machine, Grinder, Extraction):
        db.execute(
            update(model)
            .where(model.user_id == user.id, model.photo_id == file_id)
            .values(photo_id=None)
        )

    rel_path = record.relative_path
    db.delete(record)
    db.commit()
    delete_upload_file(settings, rel_path)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
