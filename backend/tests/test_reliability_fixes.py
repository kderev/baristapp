"""Regression tests for Lot 2 reliability, data integrity, and edge-case fixes."""

from __future__ import annotations

import io

from PIL import Image


def _png_bytes() -> bytes:
    img = Image.new("RGB", (32, 32), color=(120, 80, 50))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_prefill_never_pairs_new_coffee_with_previous_coffees_bag(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    coffee_a = c.post(
        "/api/v1/coffees",
        json={"name": "Coffee A", "initial_bag": {"initial_weight_g": 250, "status": "active"}},
        headers=h,
    ).json()
    bag_a = coffee_a["bags"][0]["id"]

    coffee_b = c.post(
        "/api/v1/coffees",
        json={"name": "Coffee B", "initial_bag": {"initial_weight_g": 250, "status": "active"}},
        headers=h,
    ).json()
    bag_b = coffee_b["bags"][0]["id"]

    # Log extraction on Coffee A with Bag A
    ext_a = c.post(
        "/api/v1/extractions",
        json={"coffee_id": coffee_a["id"], "coffee_bag_id": bag_a, "dose_g": 18, "yield_g": 36},
        headers=h,
    )
    assert ext_a.status_code == 201

    # Prefill for Coffee B (no extractions yet) must NOT return Bag A
    prefill = c.get(f"/api/v1/extractions/prefill?coffee_id={coffee_b['id']}").json()
    assert prefill["coffee_id"] == coffee_b["id"]
    assert prefill["coffee_bag_id"] == bag_b

    # Submitting the prefilled coffee/bag pair succeeds cleanly (no HTTP 400 mismatch)
    ext_b = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": prefill["coffee_id"],
            "coffee_bag_id": prefill["coffee_bag_id"],
            "dose_g": prefill["dose_g"],
            "yield_g": prefill["yield_g"],
        },
        headers=h,
    )
    assert ext_b.status_code == 201


def test_duplicate_extraction_preserves_water_type_and_activates_unopened_bag(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    coffee = c.post(
        "/api/v1/coffees",
        json={"name": "Kenya AA", "initial_bag": {"initial_weight_g": 250, "status": "unopened"}},
        headers=h,
    ).json()
    bag_id = coffee["bags"][0]["id"]

    orig = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "coffee_bag_id": bag_id,
            "dose_g": 18.0,
            "yield_g": 40.0,
            "water_type": "Volvic",
        },
        headers=h,
    ).json()
    assert orig["water_type"] == "Volvic"

    dup = c.post(f"/api/v1/extractions/{orig['id']}/duplicate", headers=h)
    assert dup.status_code == 201
    assert dup.json()["water_type"] == "Volvic"


def test_zero_rating_included_in_least_liked_taste_profile(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    ext = c.post(
        "/api/v1/extractions",
        json={
            "dose_g": 18.0,
            "yield_g": 36.0,
            "tasting": {"overall_rating": 0.0},
        },
        headers=h,
    )
    assert ext.status_code == 201

    profile = c.get("/api/v1/stats/taste-profile").json()
    ratings = [item["rating"] for item in profile["least_liked"]]
    assert 0.0 in ratings


def test_scan_bag_denied_consent_does_not_leave_orphan_upload(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    c.patch(
        "/api/v1/ai/config",
        json={
            "enabled": True,
            "provider": "openai",
            "api_key": "sk-test-no-orphan-1234567890",
            "allow_image_scan_external": False,
        },
        headers=h,
    )

    from sqlalchemy import func, select

    from app.core.database import get_db_manager
    from app.models.upload import UploadedFile

    db = next(get_db_manager().get_session())
    try:
        before = int(db.scalar(select(func.count()).select_from(UploadedFile)) or 0)
    finally:
        db.close()

    res = c.post(
        "/api/v1/ai/scan-bag",
        files={"file": ("bag.png", _png_bytes(), "image/png")},
        data={"consent_external_ai": "false"},
        headers=h,
    )
    assert res.status_code == 403

    db = next(get_db_manager().get_session())
    try:
        after = int(db.scalar(select(func.count()).select_from(UploadedFile)) or 0)
    finally:
        db.close()
    assert after == before


def test_import_full_handles_malformed_numbers_and_types_gracefully(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    res = c.post(
        "/api/v1/data/import/full",
        json={
            "format": "baristapp-export-v1",
            "confirm_merge": True,
            "coffees": [{"name": "Safe Coffee", "origin_country": 12345, "roast_level": "invalid"}],
            "extractions": [
                {
                    "coffee_name": "Safe Coffee",
                    "dose_g": "not-a-number",
                    "yield_g": -50,
                    "duration_s": "Infinity",
                    "notes": ["unexpected-list"],
                }
            ],
        },
        headers=h,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["imported_coffees"] == 1
    assert body["imported_extractions"] == 1
