"""Tests for AI provider config encryption, SSRF protection, Coach AI + AI-free fallback, and Bag Scanner."""

from __future__ import annotations

import io
from unittest.mock import patch

from PIL import Image

from app.services.ai_providers import AIChatResult


def _make_png() -> bytes:
    img = Image.new("RGB", (60, 60), color=(90, 60, 40))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_ai_config_encryption_ssrf_and_ollama_lan(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Disabled by default, zero keys
    initial = c.get("/api/v1/ai/config").json()
    assert initial["enabled"] is False
    assert initial["has_api_key"] is False

    # SSRF: reject cloud metadata IP even on Ollama/custom provider
    ssrf_meta = c.patch(
        "/api/v1/ai/config",
        json={"provider": "ollama", "api_base_url": "http://169.254.169.254/latest"},
        headers=h,
    )
    assert ssrf_meta.status_code == 400

    # SSRF: reject private IP on OpenAI provider
    ssrf_private = c.patch(
        "/api/v1/ai/config",
        json={"provider": "openai", "api_base_url": "http://192.168.1.10:8080"},
        headers=h,
    )
    assert ssrf_private.status_code == 400

    # SSRF: reject file:// scheme
    ssrf_scheme = c.patch(
        "/api/v1/ai/config",
        json={"provider": "ollama", "api_base_url": "file:///etc/passwd"},
        headers=h,
    )
    assert ssrf_scheme.status_code == 400

    # LAN URL is explicitly allowed for Ollama hosted on another LAN machine
    ollama_ok = c.patch(
        "/api/v1/ai/config",
        json={
            "enabled": True,
            "provider": "ollama",
            "model_name": "llama3.2",
            "api_base_url": "http://192.168.1.42:11434",
        },
        headers=h,
    )
    assert ollama_ok.status_code == 200
    assert ollama_ok.json()["api_base_url"] == "http://192.168.1.42:11434"

    # API key saved encrypted and NEVER returned in plaintext
    saved = c.patch(
        "/api/v1/ai/config",
        json={
            "enabled": True,
            "provider": "openai",
            "api_base_url": "https://api.openai.com/v1",
            "api_key": "sk-super-secret-test-key-1234567890",
            "monthly_request_limit": 2,
        },
        headers=h,
    )
    assert saved.status_code == 200
    data = saved.json()
    assert data["has_api_key"] is True
    assert "sk-super-secret" not in str(data)
    assert data["key_hint"] == "sk-s••••7890"


def test_coach_works_without_ai_and_isolates_conversations(auth_client, second_user_client) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    # Log a real extraction so deterministic fallback uses real data
    c1.post(
        "/api/v1/extractions",
        json={
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 21.0,
            "tasting": {"overall_rating": 6.0, "acidity_quality": "unpleasant_sharp"},
        },
        headers=h1,
    )

    # AI is disabled -> Coach responds cleanly using deterministic rules without any API key
    ask = c1.post(
        "/api/v1/ai/coach/ask",
        json={"message": "Pourquoi mon espresso est-il trop acide ?"},
        headers=h1,
    )
    assert ask.status_code == 200, ask.text
    conv = ask.json()
    assert len(conv["messages"]) == 2
    assert conv["messages"][1]["provider_used"] == "deterministic_rules"
    assert "Faits observés" in conv["messages"][1]["content"]

    conv_id = conv["id"]

    # Second user cannot read or delete user 1's conversation
    assert c2.get("/api/v1/ai/conversations").json() == []
    assert c2.get(f"/api/v1/ai/conversations/{conv_id}").status_code == 404
    assert c2.delete(f"/api/v1/ai/conversations/{conv_id}", headers=h2).status_code == 404

    # Delete conversation works for owner
    assert c1.delete(f"/api/v1/ai/conversations/{conv_id}", headers=h1).status_code == 204


def test_bag_scan_manual_fallback_consent_gate_and_mocked_ai(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # 1. With AI disabled: saves sanitized photo and returns manual_only
    manual_scan = c.post(
        "/api/v1/ai/scan-bag",
        files={"file": ("bag.png", _make_png(), "image/png")},
        headers=h,
    )
    assert manual_scan.status_code == 200, manual_scan.text
    assert manual_scan.json()["used_provider"] == "manual_only"
    assert manual_scan.json()["photo_id"] is not None

    # 2. Enable external AI provider (OpenAI) -> without consent must return 403!
    c.patch(
        "/api/v1/ai/config",
        json={
            "enabled": True,
            "provider": "openai",
            "api_key": "sk-test-key-abcdef123456",
            "allow_image_scan_external": False,
        },
        headers=h,
    )
    denied = c.post(
        "/api/v1/ai/scan-bag",
        files={"file": ("bag.png", _make_png(), "image/png")},
        data={"consent_external_ai": "false"},
        headers=h,
    )
    assert denied.status_code == 403

    # 3. With explicit consent + mocked provider response -> parses visible fields & uncertain_fields
    fake_ai = AIChatResult(
        content='{"name": "Kirinyaga Peaberry", "roaster": "Mokxa", "origin_country": "Kenya", "process": "Washed", "roast_level": "light_medium", "advertised_notes": ["Cassis", "Pamplemousse"], "initial_weight_g": 250, "uncertain_fields": ["roast_date"]}',
        provider="openai",
        model="gpt-4o-mini",
    )
    with patch("app.api.v1.ai.call_ai_chat", return_value=fake_ai):
        ok_scan = c.post(
            "/api/v1/ai/scan-bag",
            files={"file": ("bag.png", _make_png(), "image/png")},
            data={"consent_external_ai": "true"},
            headers=h,
        )
    assert ok_scan.status_code == 200, ok_scan.text
    res = ok_scan.json()
    assert res["name"] == "Kirinyaga Peaberry"
    assert res["roaster"] == "Mokxa"
    assert res["origin_country"] == "Kenya"
    assert res["advertised_notes"] == ["Cassis", "Pamplemousse"]
    assert res["uncertain_fields"] == ["roast_date"]
    assert res["altitude"] is None  # Absent field never invented!
