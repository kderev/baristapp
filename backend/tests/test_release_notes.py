"""Tests for app version reporting and once-per-version last_seen_release tracking."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app import __version__


def test_release_version_and_last_seen_release_lifecycle(client: TestClient) -> None:
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["version"] == __version__

    boot = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "release-user@baristapp.dev",
            "password": "StrongPassword2026!",
            "display_name": "Killian",
            "locale": "fr",
        },
    )
    assert boot.status_code == 201
    csrf = boot.json()["csrf_token"]
    assert boot.json()["last_seen_release"] is None

    # Completing onboarding initializes last_seen_release to the current app version
    onb = client.post(
        "/api/v1/profile/onboarding",
        headers={"X-CSRF-Token": csrf},
        json={
            "display_name": "Killian",
            "experience_level": "amateur",
            "goals": ["consistency"],
            "preferred_methods": ["espresso"],
            "preferred_drinks": ["espresso"],
            "aroma_preferences": ["chocolate"],
            "preferred_roast_levels": ["medium"],
            "locale": "fr",
            "theme": "system",
            "default_timer_convention": "pump_start",
        },
    )
    assert onb.status_code == 200
    assert onb.json()["last_seen_release"] == __version__

    # Simulate an existing user from v1.2.1 upgrading and acknowledging the latest release
    patch_old = client.patch(
        "/api/v1/profile",
        headers={"X-CSRF-Token": csrf},
        json={"last_seen_release": "1.2.1"},
    )
    assert patch_old.status_code == 200
    assert patch_old.json()["last_seen_release"] == "1.2.1"

    me_old = client.get("/api/v1/auth/me")
    assert me_old.status_code == 200
    assert me_old.json()["last_seen_release"] == "1.2.1"

    patch_new = client.patch(
        "/api/v1/profile",
        headers={"X-CSRF-Token": csrf},
        json={"last_seen_release": __version__},
    )
    assert patch_new.status_code == 200
    assert patch_new.json()["last_seen_release"] == __version__

    profile = client.get("/api/v1/profile")
    assert profile.status_code == 200
    assert profile.json()["last_seen_release"] == __version__
