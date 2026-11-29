"""Tests for automated online SQLite WAL backups API & rotation."""

from __future__ import annotations

import io
import tarfile

from fastapi.testclient import TestClient


def test_backup_run_list_download_and_delete(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "backup-admin@baristapp.dev",
            "password": "StrongPassword2026!",
            "display_name": "Admin",
            "locale": "fr",
        },
    )
    assert resp.status_code == 201
    csrf = resp.json()["csrf_token"]

    # Initially empty list
    initial = client.get("/api/v1/backups")
    assert initial.status_code == 200
    assert initial.json()["backups"] == []

    # Trigger immediate online backup
    created = client.post("/api/v1/backups/run", headers={"X-CSRF-Token": csrf})
    assert created.status_code == 201
    bkp = created.json()
    assert bkp["filename"].startswith("baristapp_backup_")
    assert bkp["filename"].endswith(".tar.gz")
    assert bkp["size_bytes"] > 0

    # Download archive and verify valid tar.gz containing baristapp.db
    dl = client.get(f"/api/v1/backups/{bkp['filename']}/download")
    assert dl.status_code == 200
    with tarfile.open(fileobj=io.BytesIO(dl.content), mode="r:gz") as tar:
        names = tar.getnames()
        assert "baristapp.db" in names

    # Reject path traversal
    bad = client.get("/api/v1/backups/..%2Fbaristapp.db/download")
    assert bad.status_code in (400, 404)

    # Delete backup cleanly
    deleted = client.delete(
        f"/api/v1/backups/{bkp['filename']}",
        headers={"X-CSRF-Token": csrf},
    )
    assert deleted.status_code == 204
    assert client.get("/api/v1/backups").json()["backups"] == []
