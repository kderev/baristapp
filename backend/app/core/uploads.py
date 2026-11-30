"""Secure image upload processing: size checks, Pillow verification, EXIF stripping, WebP re-encoding."""

from __future__ import annotations

import asyncio
import io
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import Settings

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "GIF"}
MAX_IMAGE_DIMENSION = 2048
MAX_IMAGE_PIXELS = 25_000_000


def _sanitize_image_bytes(raw_bytes: bytes) -> bytes:
    """Decode, verify, strip EXIF, resize, and re-encode image bytes as WebP."""
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            if img.width * img.height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Image resolution exceeds maximum allowed pixel count.",
                )
            img.verify()

        with Image.open(io.BytesIO(raw_bytes)) as img:
            if img.format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Unsupported image format. Allowed: JPEG, PNG, WebP, GIF.",
                )
            if img.width * img.height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Image resolution exceeds maximum allowed pixel count.",
                )

            # Respect orientation tag before stripping all EXIF metadata
            img = ImageOps.exif_transpose(img)

            # Convert to RGB/RGBA without attaching any EXIF/ICC/info metadata
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                clean_img = img.convert("RGBA")
            else:
                clean_img = img.convert("RGB")

            # Constrain extreme resolutions to preserve Raspberry Pi storage & mobile bandwidth
            if clean_img.width > MAX_IMAGE_DIMENSION or clean_img.height > MAX_IMAGE_DIMENSION:
                clean_img.thumbnail(
                    (MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION), Image.Resampling.LANCZOS
                )

            output_buffer = io.BytesIO()
            clean_img.save(output_buffer, format="WEBP", quality=85, method=4)
            return output_buffer.getvalue()
    except HTTPException:
        raise
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or corrupted image file.",
        ) from exc


async def process_and_save_image(
    upload: UploadFile,
    settings: Settings,
    user_id: str,
) -> tuple[str, str, str, int]:
    """Validate, strip EXIF, resize if huge, and re-encode an uploaded image as clean WebP.

    Returns (file_id, relative_path, mime_type, size_bytes).
    """
    max_bytes = settings.max_upload_bytes
    chunks: list[bytes] = []
    total_read = 0

    while True:
        chunk = await upload.read(64 * 1024)
        if not chunk:
            break
        total_read += len(chunk)
        if total_read > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"Image exceeds maximum allowed size of {settings.max_upload_mb} MB.",
            )
        chunks.append(chunk)

    raw_bytes = b"".join(chunks)
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    sanitized_bytes = await asyncio.to_thread(_sanitize_image_bytes, raw_bytes)

    file_id = str(uuid.uuid4())
    user_dir = settings.uploads_dir / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    relative_path = f"{user_id}/{file_id}.webp"
    dest_path = settings.uploads_dir / relative_path
    dest_path.write_bytes(sanitized_bytes)

    return file_id, relative_path, "image/webp", len(sanitized_bytes)


def resolve_upload_path(settings: Settings, relative_path: str) -> Path:
    """Safely resolve a stored relative path inside uploads_dir, rejecting traversal."""
    base = settings.uploads_dir.resolve()
    candidate = (base / relative_path).resolve()
    if not candidate.is_relative_to(base):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid upload path.")
    return candidate


def delete_upload_file(settings: Settings, relative_path: str) -> None:
    try:
        path = resolve_upload_path(settings, relative_path)
        if path.exists() and path.is_file():
            path.unlink()
    except (HTTPException, OSError):
        pass
