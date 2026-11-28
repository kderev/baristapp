"""Dashboard Today tests verifying zero invented advice on empty state and real metrics when populated."""

from __future__ import annotations


def test_dashboard_empty_and_populated_states(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Empty state: strictly honest, zero invented recommendations or coffees
    empty = c.get("/api/v1/dashboard/today")
    assert empty.status_code == 200
    d0 = empty.json()
    assert d0["display_name"] == "Kevin"
    assert d0["has_extractions"] is False
    assert d0["active_coffee"] is None
    assert d0["last_extraction"] is None
    assert d0["factual_note_key"] is None
    assert d0["progress"]["total_extractions"] == 0
    assert d0["progress"]["avg_rating_overall"] is None

    # Add active coffee + two rated extractions (one reference, one sharper acidity)
    coffee = c.post(
        "/api/v1/coffees",
        json={
            "name": "Colombia Pink Bourbon",
            "roaster": "Kawa",
            "status": "active",
            "initial_bag": {
                "roast_date": "2026-11-20",
                "initial_weight_g": 250.0,
                "price": 17.0,
                "currency": "EUR",
                "status": "active",
            },
        },
        headers=h,
    ).json()
    bag_id = coffee["bags"][0]["id"]

    e1 = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "coffee_bag_id": bag_id,
            "dose_g": 18.0,
            "yield_g": 40.0,
            "duration_s": 28.0,
            "is_reference": True,
            "tasting": {"overall_rating": 9.0, "acidity_quality": "pleasant_fruity"},
        },
        headers=h,
    ).json()

    e2 = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "coffee_bag_id": bag_id,
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 21.0,
            "tasting": {"overall_rating": 6.5, "acidity_quality": "unpleasant_sharp"},
        },
        headers=h,
    ).json()

    pop = c.get("/api/v1/dashboard/today")
    assert pop.status_code == 200
    d1 = pop.json()
    assert d1["has_extractions"] is True
    assert d1["active_coffee"]["name"] == "Colombia Pink Bourbon"
    assert d1["active_coffee"]["remaining_weight_g"] == 214.0
    assert d1["active_coffee"]["estimated_remaining_shots"] == 11
    assert d1["last_extraction"]["id"] == e2["id"]
    assert d1["best_extraction_for_active_coffee"]["id"] == e1["id"]
    assert d1["reference_extraction_for_active_coffee"]["id"] == e1["id"]
    assert d1["factual_note_key"] == "last_shot_sharp_acidity"
    assert d1["progress"]["total_extractions"] == 2
    assert d1["progress"]["avg_rating_overall"] == 7.8
