"""Regression tests for Lot 1 security & production hardening fixes."""

from __future__ import annotations

import socket
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.core.crypto import validate_outbound_url
from app.core.database import get_db_manager
from app.models.user import User, WebAuthnCredential


def test_ssrf_blocks_trailing_dots_noncanonical_ips_and_dns_private() -> None:
    blocked_urls = [
        "http://metadata.google.internal./computeMetadata/v1/",
        "http://localhost./api",
        "http://2852039166/latest/meta-data",
        "http://0x7f000001:8080",
        "http://0177.0.0.1:8080",
        "http://[::ffff:169.254.169.254]/latest",
        "http://user:pass@api.openai.com/v1",
    ]
    for url in blocked_urls:
        with pytest.raises(HTTPException) as exc:
            validate_outbound_url(url, allow_local_network=False)
        assert exc.value.status_code == 400, f"Expected 400 for {url}"

    # DNS resolving to cloud metadata must be rejected even when allow_local_network=True
    fake_meta_addr = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("169.254.169.254", 80))]
    with patch("app.core.crypto.socket.getaddrinfo", return_value=fake_meta_addr):
        with pytest.raises(HTTPException) as exc:
            validate_outbound_url("http://rebind.example.com", allow_local_network=True)
        assert exc.value.status_code == 400

    # DNS resolving to RFC1918 must be rejected when allow_local_network=False
    fake_lan_addr = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 443))]
    with patch("app.core.crypto.socket.getaddrinfo", return_value=fake_lan_addr):
        with pytest.raises(HTTPException) as exc:
            validate_outbound_url("https://internal-alias.example.com", allow_local_network=False)
        assert exc.value.status_code == 400


def test_passkey_login_options_never_dumps_cross_user_credentials(client: TestClient) -> None:
    boot = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "pk-owner@baristapp.dev",
            "password": "StrongPassword2026!",
            "locale": "fr",
        },
    )
    assert boot.status_code == 201
    user_id = boot.json()["user"]["id"]

    # Insert a stored passkey directly to simulate a registered credential
    db = next(get_db_manager().get_session())
    try:
        db.add(
            WebAuthnCredential(
                user_id=user_id,
                credential_id="secret-cred-id-should-not-leak",
                public_key="cHVibGljLWtleQ",
                sign_count=0,
                device_name="iPhone",
                transports=["internal"],
            )
        )
        db.commit()
    finally:
        db.close()

    # Unauthenticated login/options must NEVER return stored credential IDs in allowCredentials
    for payload in ({}, {"email": "nonexistent@example.com"}, {"email": "pk-owner@baristapp.dev"}):
        res = client.post(
            "/api/v1/auth/passkeys/login/options",
            json=payload,
            headers={"Origin": "https://baristapp.example.com"},
        )
        assert res.status_code == 200
        opts = res.json()["options"]
        assert opts.get("allowCredentials", []) == []
        assert "secret-cred-id-should-not-leak" not in res.text
        assert opts.get("userVerification") == "required"


def test_cross_tenant_fk_idor_blocked_on_recipes_coach_and_maintenance(
    auth_client, second_user_client
) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    coffee = c1.post("/api/v1/coffees", json={"name": "User1 Secret Coffee"}, headers=h1).json()
    machine = c1.post(
        "/api/v1/equipment/machines",
        json={"brand": "La Marzocco", "model": "Linea Micra"},
        headers=h1,
    ).json()

    # User 2 cannot attach User 1's coffee or machine to a recipe
    bad_recipe = c2.post(
        "/api/v1/recipes",
        json={"title": "Stolen Ref", "coffee_id": coffee["id"]},
        headers=h2,
    )
    assert bad_recipe.status_code == 404

    bad_recipe_m = c2.post(
        "/api/v1/recipes",
        json={"title": "Stolen Machine Ref", "machine_id": machine["id"]},
        headers=h2,
    )
    assert bad_recipe_m.status_code == 404

    # User 2 cannot attach User 1's coffee to a coach conversation
    bad_coach = c2.post(
        "/api/v1/ai/coach/ask",
        json={"message": "Help", "coffee_id": coffee["id"]},
        headers=h2,
    )
    assert bad_coach.status_code == 404

    # User 2 cannot attach User 1's machine to a maintenance schedule
    bad_maint = c2.post(
        "/api/v1/maintenance/schedules",
        json={
            "task_type": "backflush",
            "title": "Backflush",
            "equipment_kind": "machine",
            "equipment_id": machine["id"],
            "interval_days": 14,
        },
        headers=h2,
    )
    assert bad_maint.status_code == 404


def test_csv_formula_injection_sanitized_and_csp_header_present(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    coffee = c.post(
        "/api/v1/coffees",
        json={"name": "=CMD|' /C calc'!A0", "comments": "+SUM(A1:A2)"},
        headers=h,
    )
    assert coffee.status_code == 201
    assert "Content-Security-Policy" in coffee.headers

    ext = c.post(
        "/api/v1/extractions",
        json={"coffee_id": coffee.json()["id"], "notes": "@HYPERLINK(\"http://evil\")"},
        headers=h,
    )
    assert ext.status_code == 201

    coffees_csv = c.get("/api/v1/data/export/coffees.csv").text
    assert "'=CMD" in coffees_csv
    assert "'+SUM(A1:A2)" in coffees_csv

    ext_csv = c.get("/api/v1/data/export/extractions.csv").text
    assert "'@HYPERLINK" in ext_csv


def test_ntfy_topic_validation_and_ha_token_revocation_and_inactive_user(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Path traversal in ntfy_topic rejected
    bad_topic = c.patch(
        "/api/v1/integrations/preferences",
        json={"ntfy_url": "http://192.168.1.50:8080", "ntfy_topic": "../admin?x=1"},
        headers=h,
    )
    assert bad_topic.status_code == 400

    # Generate and revoke HA token
    tok_res = c.post("/api/v1/integrations/home-assistant/token", headers=h)
    assert tok_res.status_code == 200
    token = tok_res.json()["token"]
    assert (
        c.get(
            "/api/v1/integrations/home-assistant/summary",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code
        == 200
    )

    # Inactive user rejected on HA summary
    me = c.get("/api/v1/auth/me").json()
    db = next(get_db_manager().get_session())
    try:
        u = db.get(User, me["user"]["id"])
        assert u is not None
        u.is_active = False
        db.commit()
    finally:
        db.close()

    assert (
        c.get(
            "/api/v1/integrations/home-assistant/summary",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code
        == 401
    )

    # Re-enable user and test explicit revocation
    db = next(get_db_manager().get_session())
    try:
        u = db.get(User, me["user"]["id"])
        assert u is not None
        u.is_active = True
        db.commit()
    finally:
        db.close()

    revoke = c.delete("/api/v1/integrations/home-assistant/token", headers=h)
    assert revoke.status_code == 204
    assert (
        c.get(
            "/api/v1/integrations/home-assistant/summary",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code
        == 401
    )
