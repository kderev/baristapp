"""Authentication, CSRF, rate-limiting, security headers, and account deletion tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.core.database import reset_db_manager
from app.core.security import auth_rate_limiter
from app.main import create_app
from tests.conftest import run_alembic_upgrade


def test_uninitialized_status_and_bootstrap_flow(client: TestClient) -> None:
    status_resp = client.get("/api/v1/auth/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["initialized"] is False
    assert status_resp.json()["authenticated"] is False

    # Security headers must be present
    assert status_resp.headers["x-content-type-options"] == "nosniff"
    assert status_resp.headers["x-frame-options"] == "DENY"

    # Unauthenticated request to protected endpoint must fail with 401
    assert client.get("/api/v1/coffees").status_code == 401

    # Weak password rejected
    weak = client.post(
        "/api/v1/auth/bootstrap",
        json={"email": "admin@example.com", "password": "short"},
    )
    assert weak.status_code == 422

    # Valid bootstrap creates first admin and sets HttpOnly session cookie
    boot = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "Admin@Example.com",
            "password": "VeryStrongPassword123!",
            "display_name": "Chef",
        },
    )
    assert boot.status_code == 201
    data = boot.json()
    assert data["user"]["email"] == "admin@example.com"
    assert data["user"]["role"] == "admin"
    csrf = data["csrf_token"]

    # Second bootstrap must be rejected with 409
    second = client.post(
        "/api/v1/auth/bootstrap",
        json={"email": "attacker@example.com", "password": "AnotherStrongPassword123!"},
    )
    assert second.status_code == 409

    # Mutating authenticated request without CSRF token must fail with 403
    no_csrf = client.post("/api/v1/coffees", json={"name": "Test Coffee"})
    assert no_csrf.status_code == 403

    # Wrong CSRF token must fail with 403
    bad_csrf = client.post(
        "/api/v1/coffees",
        json={"name": "Test Coffee"},
        headers={"X-CSRF-Token": "wrong-token"},
    )
    assert bad_csrf.status_code == 403

    # Valid CSRF token succeeds
    ok_resp = client.post(
        "/api/v1/coffees",
        json={"name": "Ethiopia Yirgacheffe"},
        headers={"X-CSRF-Token": csrf},
    )
    assert ok_resp.status_code == 201

    # Logout invalidates session
    logout = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf})
    assert logout.status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401

    # Login back in works
    login_bad = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "WrongPassword123!"},
    )
    assert login_bad.status_code == 401

    login_ok = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "VeryStrongPassword123!"},
    )
    assert login_ok.status_code == 200
    assert login_ok.json()["user"]["email"] == "admin@example.com"


def test_registration_disabled_and_rate_limiting(tmp_path) -> None:
    auth_rate_limiter.reset()
    settings = Settings(
        data_dir=tmp_path / "data",
        secret_key="another-test-secret-key-at-least-32-chars-long",
        allow_registration=False,
        auth_rate_limit_max=3,
        auth_rate_limit_window_s=60,
    )
    settings.ensure_directories()
    run_alembic_upgrade(settings.resolved_database_url)
    reset_db_manager(settings)
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings

    with TestClient(app) as c:
        resp = c.post(
            "/api/v1/auth/bootstrap",
            json={"email": "owner@example.com", "password": "VeryStrongPassword123!"},
        )
        assert resp.status_code == 201

        reg = c.post(
            "/api/v1/auth/register",
            json={"email": "intruder@example.com", "password": "VeryStrongPassword123!"},
        )
        assert reg.status_code == 403

        # Trigger login rate limit (3 attempts allowed, 4th returns 429)
        for _ in range(3):
            r = c.post(
                "/api/v1/auth/login", json={"email": "owner@example.com", "password": "wrong"}
            )
            assert r.status_code == 401
        r4 = c.post("/api/v1/auth/login", json={"email": "owner@example.com", "password": "wrong"})
        assert r4.status_code == 429


def test_account_deletion_removes_user_and_sessions(auth_client) -> None:
    c, csrf = auth_client
    bad = c.request(
        "DELETE",
        "/api/v1/auth/account",
        json={"password": "StrongPassword123!", "confirm_text": "NOPE"},
        headers={"X-CSRF-Token": csrf},
    )
    assert bad.status_code == 400

    ok = c.request(
        "DELETE",
        "/api/v1/auth/account",
        json={"password": "StrongPassword123!", "confirm_text": "DELETE"},
        headers={"X-CSRF-Token": csrf},
    )
    assert ok.status_code == 204
    assert c.get("/api/v1/auth/me").status_code == 401
    assert c.get("/api/v1/auth/status").json()["initialized"] is False
