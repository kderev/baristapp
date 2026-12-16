"""Owner-scoped secure image upload and retrieval endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.uploads import delete_upload_file, process_and_save_image, resolve_upload_path
from app.models.budget import BudgetExpense
from app.models.coffee import Coffee
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction
from app.models.upload import UploadedFile
from app.models.user import User

router = APIRouter(prefix="/uploads", tags=["uploads"])


PHOTO_REFERENCES = (
    (Coffee, Coffee.photo_id),
    (Machine, Machine.photo_id),
    (Grinder, Grinder.photo_id),
    (Extraction, Extraction.photo_id),
    (BudgetExpense, BudgetExpense.receipt_photo_id),
)


def commit_with_photo_cleanup(
    db: Session, user_id: str, file_id: str | None, settings: Settings
) -> None:
    """Flush the parent deletion, then remove only unreferenced uploads after a successful commit."""
    path = None
    if file_id:
        db.flush()
        if not any(
            db.scalar(select(model.id).where(model.user_id == user_id, column == file_id).limit(1))
            for model, column in PHOTO_REFERENCES
        ):
            record = db.scalar(
                select(UploadedFile).where(
                    UploadedFile.user_id == user_id, UploadedFile.id == file_id
                )
            )
            if record:
                path = record.relative_path
                db.delete(record)
    db.commit()
    if path:
        delete_upload_file(settings, path)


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

    for model, column in PHOTO_REFERENCES:
        db.execute(
            update(model).where(model.user_id == user.id, column == file_id).values({column: None})
        )

    rel_path = record.relative_path
    db.delete(record)
    db.commit()
    delete_upload_file(settings, rel_path)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
