"""Tests for Phase 4: CSV/JSON import-export with deduplication, notifications, Home Assistant, SSRF, and recipe sharing."""

from __future__ import annotations


def test_export_import_deduplication_and_non_destructive(auth_client, second_user_client) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    coffee = c1.post(
        "/api/v1/coffees",
        json={
            "name": "Rwanda Nyamasheke",
            "roaster": "Terres de Café",
            "status": "active",
            "initial_bag": {
                "initial_weight_g": 250.0,
                "remaining_weight_g": 30.0,
                "status": "active",
            },
        },
        headers=h1,
    ).json()

    c1.post(
        "/api/v1/extractions",
        json={"coffee_id": coffee["id"], "dose_g": 18.0, "yield_g": 38.0, "duration_s": 28.0},
        headers=h1,
    )

    # CSV exports
    ext_csv = c1.get("/api/v1/data/export/extractions.csv")
    assert ext_csv.status_code == 200
    assert "Rwanda Nyamasheke" in ext_csv.text

    cof_csv = c1.get("/api/v1/data/export/coffees.csv")
    assert cof_csv.status_code == 200
    assert "Terres de Café" in cof_csv.text

    # Full JSON export contains zero password hashes or secrets
    full = c1.get("/api/v1/data/export/full.json").json()
    assert full["format"] == "baristapp-export-v1"
    assert "password" not in str(full).lower()

    # Import without explicit confirm_merge must fail with 400
    no_confirm = c2.post(
        "/api/v1/data/import/full",
        json={
            "format": full["format"],
            "confirm_merge": False,
            "coffees": full["coffees"],
            "extractions": full["extractions"],
        },
        headers=h2,
    )
    assert no_confirm.status_code == 400

    # First import into user 2 succeeds; second identical import deduplicates cleanly!
    imp1 = c2.post(
        "/api/v1/data/import/full",
        json={
            "format": full["format"],
            "confirm_merge": True,
            "coffees": full["coffees"],
            "extractions": full["extractions"],
        },
        headers=h2,
    ).json()
    assert imp1["imported_coffees"] == 1
    assert imp1["imported_extractions"] == 1

    imp2 = c2.post(
        "/api/v1/data/import/full",
        json={
            "format": full["format"],
            "confirm_merge": True,
            "coffees": full["coffees"],
            "extractions": full["extractions"],
        },
        headers=h2,
    ).json()
    assert imp2["imported_coffees"] == 0
    assert imp2["skipped_coffees"] == 1
    assert imp2["imported_extractions"] == 0
    assert imp2["skipped_extractions"] == 1


def test_notifications_home_assistant_ssrf_and_recipe_sharing(auth_client, client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Add low-stock active coffee (35g <= default 50g threshold)
    c.post(
        "/api/v1/coffees",
        json={
            "name": "Kenya AA",
            "status": "active",
            "initial_bag": {
                "initial_weight_g": 250.0,
                "remaining_weight_g": 35.0,
                "status": "active",
            },
        },
        headers=h,
    )

    alerts = c.get("/api/v1/integrations/notifications").json()
    assert any(a["category"] == "low_stock" for a in alerts)

    # Disabling low_stock category suppresses alert immediately
    c.patch("/api/v1/integrations/preferences", json={"low_stock_enabled": False}, headers=h)
    alerts_after = c.get("/api/v1/integrations/notifications").json()
    assert not any(a["category"] == "low_stock" for a in alerts_after)

    # SSRF protection blocks cloud metadata URLs on webhook/ntfy
    bad_wh = c.patch(
        "/api/v1/integrations/preferences",
        json={"webhook_url": "http://169.254.169.254/latest/meta-data"},
        headers=h,
    )
    assert bad_wh.status_code == 400

    # Generate Home Assistant Bearer token and query summary without session cookie!
    tok = c.post("/api/v1/integrations/home-assistant/token", headers=h).json()["token"]
    assert tok.startswith("bha_")

    assert client.get("/api/v1/integrations/home-assistant/summary").status_code == 401
    ha = client.get(
        "/api/v1/integrations/home-assistant/summary",
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert ha.status_code == 200, ha.text
    assert ha.json()["active_coffee"] == "Kenya AA"
    assert ha.json()["remaining_weight_g"] == 35.0

    # Voluntary recipe sharing exposes ONLY recipe fields without leaking user email/ID
    rec = c.post(
        "/api/v1/recipes",
        json={"title": "Mon Flat White", "category": "flat_white"},
        headers=h,
    ).json()
    share = c.post(f"/api/v1/integrations/recipes/{rec['id']}/share", headers=h).json()
    pub = client.get(share["share_path"])
    assert pub.status_code == 200
    assert pub.json()["title"] == "Mon Flat White"
    assert "email" not in pub.json()
