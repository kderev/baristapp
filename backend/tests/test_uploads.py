"""Image upload sanitization (Pillow re-encoding, EXIF stripping), size limit, and owner-scoped access tests."""

from __future__ import annotations

import io

from PIL import Image


def _make_jpeg_with_exif() -> bytes:
    img = Image.new("RGB", (64, 64), color=(140, 85, 50))
    exif = Image.Exif()
    exif[271] = "SecretCameraMake"  # Make tag
    exif[272] = "iPhone 15 Pro"  # Model tag
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif)
    return buf.getvalue()


def test_upload_strips_exif_enforces_size_and_owner_scope(auth_client, second_user_client) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    # Reject non-image payload
    bad_file = c1.post(
        "/api/v1/uploads",
        files={"file": ("evil.jpg", b"<html><script>alert(1)</script></html>", "image/jpeg")},
        headers=h1,
    )
    assert bad_file.status_code == 400

    # Reject oversized payload (>1MB in test settings)
    too_big = c1.post(
        "/api/v1/uploads",
        files={"file": ("huge.jpg", b"A" * (1024 * 1024 + 100), "image/jpeg")},
        headers=h1,
    )
    assert too_big.status_code == 413

    # Upload valid JPEG with EXIF metadata
    raw_jpg = _make_jpeg_with_exif()
    assert b"SecretCameraMake" in raw_jpg

    uploaded = c1.post(
        "/api/v1/uploads",
        files={"file": ("bag.jpg", raw_jpg, "image/jpeg")},
        headers=h1,
    )
    assert uploaded.status_code == 201, uploaded.text
    file_id = uploaded.json()["id"]
    assert uploaded.json()["mime_type"] == "image/webp"

    # Owner can fetch image and EXIF is completely stripped
    fetched = c1.get(f"/api/v1/uploads/{file_id}")
    assert fetched.status_code == 200
    assert fetched.headers["content-type"] == "image/webp"
    assert b"SecretCameraMake" not in fetched.content
    with Image.open(io.BytesIO(fetched.content)) as clean:
        assert clean.format == "WEBP"
        assert len(clean.getexif()) == 0

    # Another user MUST NOT access or delete User 1's image
    assert c2.get(f"/api/v1/uploads/{file_id}").status_code == 404
    assert c2.delete(f"/api/v1/uploads/{file_id}", headers=h2).status_code == 404

    # Owner deletes image
    assert c1.delete(f"/api/v1/uploads/{file_id}", headers=h1).status_code == 204
    assert c1.get(f"/api/v1/uploads/{file_id}").status_code == 404
