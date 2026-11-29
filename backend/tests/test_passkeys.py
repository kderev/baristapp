"""Tests for WebAuthn / Face ID passkeys endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_passkey_registration_options_and_auth_status(client: TestClient) -> None:
    # Bootstrap first admin
    resp = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "passkey@baristapp.dev",
            "password": "StrongPassword2026!",
            "display_name": "Killian",
            "locale": "fr",
        },
    )
    assert resp.status_code == 201
    csrf = resp.json()["csrf_token"]

    # Auth status exposes has_passkeys=False initially
    status_res = client.get("/api/v1/auth/status")
    assert status_res.status_code == 200
    assert status_res.json()["has_passkeys"] is False

    # Empty passkey list
    list_res = client.get("/api/v1/auth/passkeys")
    assert list_res.status_code == 200
    assert list_res.json() == []

    # Generate registration options with Origin header (simulating iPhone Safari HTTPS)
    opt_res = client.post(
        "/api/v1/auth/passkeys/register/options",
        headers={"X-CSRF-Token": csrf, "Origin": "https://baristapp.example.com"},
    )
    assert opt_res.status_code == 200
    data = opt_res.json()
    assert data["challenge_token"]
    assert data["options"]["rp"]["id"] == "baristapp.example.com"
    assert data["options"]["rp"]["name"] == "BaristApp"
    assert data["options"]["user"]["name"] == "passkey@baristapp.dev"

    # Login options when no passkey exists returns 404 gracefully
    login_opt = client.post("/api/v1/auth/passkeys/login/options", json={})
    assert login_opt.status_code == 404
