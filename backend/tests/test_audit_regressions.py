"""Regression coverage for offline replay, AI privacy, catalog persistence and session controls."""

import io
import json
import socket
from datetime import date
from unittest.mock import patch

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from PIL import Image

from app.core.crypto import validate_outbound_url
from app.core.security import SlidingWindowRateLimiter
from app.services.ai_providers import AIChatResult

BASE = "/api/v1"


def test_ai_content_consent_and_shared_quota(auth_client):
    client, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}
    config = {
        "provider": "ollama",
        "enabled": True,
        "monthly_request_limit": 2,
        "share_profile_context": False,
    }
    assert client.patch(BASE + "/ai/config", headers=headers, json=config).is_success
    with patch("app.services.ai_usage.call_ai_chat") as chat:
        chat.return_value = AIChatResult(
            content="  Try a finer grind. ", provider="ollama", model="test"
        )
        answer = client.post(
            BASE + "/academy/coach", headers=headers, json={"question": "How?"}
        ).json()
        assert answer["used_ai"] and answer["reply"] == "Try a finer grind."
        message = json.loads(chat.call_args.kwargs["messages"][0]["content"])
        assert set(message) == {"mode", "lesson", "user_question"}
        url = BASE + "/passport/recommendations"
        code = client.get(url).json()["recommendations"][0]["code"]
        chat.return_value = AIChatResult(
            content=json.dumps({"explanations": {code: "Fruity"}}), provider="ollama", model="test"
        )
        answer = client.get(url + "?use_ai=true").json()
        assert answer["ai_used"] and answer["recommendations"][0]["why"] == "Fruity"
        assert set(json.loads(chat.call_args.kwargs["messages"][0]["content"])) == {
            "suggested_origins"
        }
        assert not client.post(BASE + "/academy/coach", headers=headers, json={}).json()["used_ai"]
        assert not client.get(url + "?use_ai=true").json()["ai_used"]
        assert chat.call_count == 2
    assert client.get(BASE + "/ai/config").json()["requests_used_month"] == 2


def test_ai_network_failure_refunds_request_and_programming_errors_surface(auth_client):
    client, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}
    client.patch(BASE + "/ai/config", headers=headers, json={"provider": "ollama", "enabled": True})
    with patch("app.services.ai_usage.call_ai_chat", side_effect=httpx.ConnectError("offline")):
        assert not client.post(BASE + "/academy/coach", headers=headers, json={}).json()["used_ai"]
    assert client.get(BASE + "/ai/config").json()["requests_used_month"] == 0
    with (
        patch("app.services.ai_usage.call_ai_chat", side_effect=AttributeError("bad field")),
        pytest.raises(AttributeError),
    ):
        client.post(BASE + "/academy/coach", headers=headers, json={})


def test_replay_duplicate_and_roundtrip(auth_client, second_user_client):
    client, csrf = auth_client
    other, token = second_user_client
    headers = {"X-CSRF-Token": csrf}
    coffee = client.post(
        BASE + "/coffees",
        headers=headers,
        json={"name": "Blend", "initial_bag": {"initial_weight_g": 250, "price": 10}},
    ).json()
    machine = client.post(
        BASE + "/equipment/machines",
        headers=headers,
        json={"brand": "A", "model": "B", "purchase_price": 500, "amortization_shots": 1000},
    ).json()
    accessory = client.post(
        BASE + "/equipment/accessories",
        headers=headers,
        json={"name": "Scale", "category": "scale"},
    ).json()
    payload = {
        "accessory_ids": [accessory["id"]],
        "client_id": "replay",
        "coffee_id": coffee["id"],
        "coffee_bag_id": coffee["bags"][0]["id"],
        "machine_id": machine["id"],
        "dose_g": 18,
        "drink_type": "cappuccino",
        "extracted_at": "2025-02-01T10:00:00Z",
        "extra_ingredients_cost": 0.2,
        "consumables_cost": 0.1,
        "tasting": {
            "overall_rating": 8.5,
            "body": 3,
            "aromas": [{"category": "stone_fruits", "descriptor": "Peach"}],
        },
    }
    url = BASE + "/extractions"
    first = client.post(url, headers=headers, json=payload)
    assert first.status_code == 201, first.text
    shot = first.json()
    assert client.post(url, headers=headers, json=payload).json()["id"] == shot["id"]
    assert (
        client.get(BASE + "/coffees/" + coffee["id"]).json()["bags"][0]["remaining_weight_g"] == 232
    )
    duplicate = client.post(url + "/" + shot["id"] + "/duplicate", headers=headers).json()
    assert duplicate["full_cost"] == shot["full_cost"] == 1.52
    assert duplicate["drink_type"] == "cappuccino"
    exported = client.get(BASE + "/data/export/full.json").json()
    other_headers = {"X-CSRF-Token": token}
    for _ in range(2):
        result = other.post(
            BASE + "/data/import/full",
            headers=other_headers,
            json={**exported, "confirm_merge": True},
        )
        assert result.is_success, result.text
    restored = other.get(BASE + "/data/export/full.json").json()
    assert len(restored["coffees"][0]["bags"]) == len(restored["machines"]) == 1
    assert len(restored["extractions"]) == 2
    rated = next(e for e in restored["extractions"] if e["tasting"])
    assert rated["coffee_id"] == restored["coffees"][0]["id"] != coffee["id"]
    assert rated["coffee_bag_id"] == restored["coffees"][0]["bags"][0]["id"]
    assert rated["machine_id"] == restored["machines"][0]["id"]
    assert rated["accessory_ids"] == [restored["accessories"][0]["id"]]
    assert rated["tasting"]["body"] == 3 and rated["tasting"]["aromas"][0]["descriptor"] == "Peach"
    assert rated["overall_rating"] == 8.5
    assert (
        other.post(url, headers=other_headers, json={"client_id": "replay"}).json()["id"]
        != shot["id"]
    )


def test_budget_exclusions_price_clear_and_currencies(auth_client):
    client, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}
    machines = BASE + "/equipment/machines"
    expenses = BASE + "/budget/expenses"
    machine = client.post(
        machines, headers=headers, json={"brand": "A", "model": "B", "purchase_price": 100}
    ).json()
    exp = client.get(expenses).json()[0]
    assert client.delete(expenses + "/" + exp["id"], headers=headers).is_success
    assert client.patch(
        machines + "/" + machine["id"], json={"purchase_price": 110}, headers=headers
    ).is_success
    client.post(BASE + "/budget/sync-catalog", headers=headers)
    assert client.get(BASE + "/dashboard/today").json()["budget_summary"]["month_spend"] == 0
    assert client.get(expenses).json() == []
    second = client.post(
        machines, headers=headers, json={"brand": "C", "model": "D", "purchase_price": 50}
    ).json()
    assert client.patch(
        machines + "/" + second["id"], json={"purchase_price": None}, headers=headers
    ).is_success
    assert client.get(expenses).json() == []
    for currency in ["EUR", "USD"]:
        client.post(
            expenses,
            headers=headers,
            json={
                "name": "Filters",
                "currency": currency,
                "price": 10,
                "purchase_date": date.today().isoformat(),
            },
        )
    data = client.get(BASE + "/budget/dashboard").json()
    assert data["kpis"]["month_spend"] == 10 and data["excluded_currencies"] == ["USD"]


def test_session_controls(auth_client, app_instance, second_user_client):
    client, csrf = auth_client
    other, other_token = second_user_client
    headers = {"X-CSRF-Token": csrf}
    sessions = BASE + "/auth/sessions"
    with TestClient(app_instance) as device:
        login = {"email": "barista@example.com", "password": "StrongPassword123!"}
        assert device.post(BASE + "/auth/login", json=login).is_success
        rows = client.get(sessions).json()
        assert len(rows) == 2 and sum(row["current"] for row in rows) == 1
        assert all("csrf_token" not in row and "token_hash" not in row for row in rows)
        target = sessions + "/" + next(row["id"] for row in rows if not row["current"])
        assert other.delete(target, headers={"X-CSRF-Token": other_token}).status_code == 404
        assert client.delete(target, headers=headers).is_success
        assert device.get(BASE + "/auth/me").status_code == 401
        assert device.post(BASE + "/auth/login", json=login).is_success
        assert client.delete(sessions + "/others", headers=headers).is_success
        assert device.get(BASE + "/auth/me").status_code == 401
        assert device.post(BASE + "/auth/login", json=login).is_success
        url = BASE + "/auth/change-password"
        change = {"current_password": "wrong", "new_password": "AnotherStrongPassword!"}
        assert client.post(url, json=change, headers=headers).status_code == 403
        change["current_password"] = login["password"]
        assert client.post(url, json=change, headers=headers).is_success
        assert device.get(BASE + "/auth/me").status_code == 401
        assert client.get(BASE + "/auth/me").is_success
        assert device.post(BASE + "/auth/login", json=login).status_code == 401
        assert device.post(
            BASE + "/auth/login", json={**login, "password": change["new_password"]}
        ).is_success


def test_bounded_limiter_and_outbound_policy(second_user_client):
    limiter = SlidingWindowRateLimiter()
    for i in range(5000):
        limiter.check(str(i), 10, 300)
    assert len(limiter._buckets) == limiter._MAX_BUCKETS
    with patch("socket.getaddrinfo", side_effect=socket.gaierror()), pytest.raises(HTTPException):
        validate_outbound_url("https://missing.example")
    other, csrf = second_user_client
    headers = {"X-CSRF-Token": csrf}
    for path, data in [
        ("/integrations/preferences", {"webhook_url": "http://192.168.1.1"}),
        ("/ai/config", {"provider": "ollama", "api_base_url": "http://127.0.0.1"}),
    ]:
        assert other.patch(BASE + path, headers=headers, json=data).status_code == 400


def test_shared_upload_and_receipt_cleanup(auth_client, test_settings):
    client, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10)).save(buffer, format="PNG")

    def upload():
        return client.post(
            BASE + "/uploads",
            headers=headers,
            files={"file": ("cup.png", buffer.getvalue(), "image/png")},
        ).json()["id"]

    photo = upload()
    coffee = client.post(
        BASE + "/coffees", headers=headers, json={"name": "House", "photo_id": photo}
    ).json()
    shot = client.post(BASE + "/extractions", headers=headers, json={"photo_id": photo}).json()
    assert client.delete(BASE + "/coffees/" + coffee["id"], headers=headers).is_success
    assert client.get(BASE + "/uploads/" + photo).is_success
    assert client.delete(BASE + "/extractions/" + shot["id"], headers=headers).is_success
    assert client.get(BASE + "/uploads/" + photo).status_code == 404
    assert not list(test_settings.uploads_dir.rglob("*.webp"))
    receipt = upload()
    assert client.post(
        BASE + "/budget/expenses",
        headers=headers,
        json={
            "name": "Milk",
            "price": 2,
            "receipt_photo_id": receipt,
            "purchase_date": date.today().isoformat(),
        },
    ).is_success
    assert client.delete(BASE + "/uploads/" + receipt, headers=headers).is_success
    assert client.get(BASE + "/budget/expenses").json()[0]["receipt_photo_id"] is None


def test_email_limit_is_shared_between_addresses(auth_client, test_settings):
    client, _ = auth_client
    test_settings.auth_rate_limit_max = 1
    with patch("app.api.v1.auth._client_key", side_effect=["login:one", "login:two"]):
        first = client.post(
            BASE + "/auth/login", json={"email": "BARISTA@example.com", "password": "no"}
        )
        second = client.post(
            BASE + "/auth/login", json={"email": "barista@example.com", "password": "no"}
        )
    assert first.status_code == 401
    assert second.status_code == 429


def test_today_read_only_and_budget_summary_matches(auth_client):
    from sqlalchemy import event

    from app.core.database import get_db_manager

    client, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}
    coffee = client.post(
        BASE + "/coffees",
        headers=headers,
        json={
            "name": "Ethiopia",
            "origin_country": "Éthiopie",
            "initial_bag": {"initial_weight_g": 250, "price": 12},
        },
    ).json()
    client.post(
        BASE + "/extractions",
        headers=headers,
        json={
            "coffee_id": coffee["id"],
            "coffee_bag_id": coffee["bags"][0]["id"],
            "dose_g": 18,
            "extra_ingredients_cost": 0.25,
        },
    )
    engine = get_db_manager().engine
    statements = []

    def track(_connection, _cursor, statement, *_args):
        statements.append(statement.strip().split()[0].upper())

    event.listen(engine, "before_cursor_execute", track)
    try:
        today = client.get(BASE + "/dashboard/today").json()
    finally:
        event.remove(engine, "before_cursor_execute", track)
    assert not set(statements) & {"UPDATE", "INSERT", "DELETE"}
    assert today["passport_summary"]["discovered_count"] == 1
    assert today["passport_summary"]["latest_country_code"] == "ET"
    budget = client.get(BASE + "/budget/dashboard").json()
    assert today["budget_summary"]["month_spend"] == budget["kpis"]["month_spend"]
    assert today["budget_summary"]["avg_cup_cost"] == budget["kpis"]["avg_direct_cup_cost"]
    assert (
        today["budget_summary"]["all_time_savings"] == budget["cafe_comparison"]["all_time_savings"]
    )
