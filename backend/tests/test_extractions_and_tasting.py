"""Extraction journal, partial data, stock reconciliation, tasting evaluation, and isolation tests."""

from __future__ import annotations


def test_partial_extraction_and_zero_dose_safety(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Partial extraction with zero dose and zero duration must succeed without division-by-zero
    resp = c.post(
        "/api/v1/extractions",
        json={
            "method": "espresso",
            "dose_g": 0.0,
            "yield_g": 36.0,
            "duration_s": 0.0,
            "notes": "Quick test",
        },
        headers=h,
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["brew_ratio"] is None
    assert data["avg_flow_rate_g_s"] is None

    # Minimal partial extraction with only notes
    resp2 = c.post("/api/v1/extractions", json={"notes": "Tasted good"}, headers=h)
    assert resp2.status_code == 201
    assert resp2.json()["brew_ratio"] is None


def test_extraction_stock_cost_tasting_duplicate_compare_and_isolation(
    auth_client, second_user_client
) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    coffee = c1.post(
        "/api/v1/coffees",
        json={
            "name": "Kenya Nyeri AA",
            "initial_bag": {
                "initial_weight_g": 250.0,
                "price": 16.0,
                "currency": "EUR",
                "status": "active",
            },
        },
        headers=h1,
    ).json()
    coffee_id = coffee["id"]
    bag_id = coffee["bags"][0]["id"]

    # Create full extraction with tasting evaluation and aroma wheel descriptors
    ext1 = c1.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee_id,
            "coffee_bag_id": bag_id,
            "method": "espresso",
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 27.0,
            "timer_convention": "pump_start",
            "tasting": {
                "overall_rating": 8.5,
                "acidity": 4,
                "acidity_quality": "pleasant_fruity",
                "bitterness": 2,
                "bitterness_quality": "balanced",
                "sweetness": 4,
                "body": 3,
                "mouthfeel": "silky",
                "balance": 4,
                "aromas": [
                    {"category": "citrus", "descriptor": "Pamplemousse", "intensity": 3},
                    {"category": "red_fruits", "descriptor": "Cassis", "intensity": 2},
                ],
            },
        },
        headers=h1,
    )
    assert ext1.status_code == 201, ext1.text
    e1 = ext1.json()
    assert e1["brew_ratio"] == 2.0
    assert e1["avg_flow_rate_g_s"] == 1.33
    assert e1["estimated_cost"] == 1.15
    assert e1["tasting"]["overall_rating"] == 8.5
    assert len(e1["tasting"]["aromas"]) == 2

    # Bag remaining weight deducted: 250 - 18 = 232
    bag_after_create = c1.get(f"/api/v1/coffees/{coffee_id}").json()["bags"][0]
    assert bag_after_create["remaining_weight_g"] == 232.0

    # Update dose from 18g to 20g -> bag remaining becomes 230g
    updated = c1.patch(f"/api/v1/extractions/{e1['id']}", json={"dose_g": 20.0}, headers=h1)
    assert updated.status_code == 200
    assert updated.json()["brew_ratio"] == 1.8
    assert c1.get(f"/api/v1/coffees/{coffee_id}").json()["bags"][0]["remaining_weight_g"] == 230.0

    # Duplicate extraction -> bag remaining becomes 210g
    dup = c1.post(f"/api/v1/extractions/{e1['id']}/duplicate", headers=h1)
    assert dup.status_code == 201
    e2 = dup.json()
    assert c1.get(f"/api/v1/coffees/{coffee_id}").json()["bags"][0]["remaining_weight_g"] == 210.0

    # Compare both extractions
    cmp_resp = c1.get("/api/v1/extractions/compare", params=[("ids", e1["id"]), ("ids", e2["id"])])
    assert cmp_resp.status_code == 200
    assert len(cmp_resp.json()) == 2

    # Update tasting independently via PUT /{id}/tasting
    tasting_put = c1.put(
        f"/api/v1/extractions/{e2['id']}/tasting",
        json={
            "overall_rating": 9.0,
            "aromas": [{"category": "floral", "descriptor": "Jasmin", "intensity": 2}],
        },
        headers=h1,
    )
    assert tasting_put.status_code == 200
    assert tasting_put.json()["tasting"]["overall_rating"] == 9.0

    # Cross-user isolation: user 2 cannot view, edit, duplicate, or delete user 1's extraction
    assert c2.get(f"/api/v1/extractions/{e1['id']}").status_code == 404
    assert (
        c2.patch(f"/api/v1/extractions/{e1['id']}", json={"notes": "evil"}, headers=h2).status_code
        == 404
    )
    assert c2.delete(f"/api/v1/extractions/{e1['id']}", headers=h2).status_code == 404
    assert (
        c2.get("/api/v1/extractions/compare", params=[("ids", e1["id"]), ("ids", e2["id"])]).json()
        == []
    )

    # Deleting duplicated extraction restores its 20g dose -> 230g
    assert c1.delete(f"/api/v1/extractions/{e2['id']}", headers=h1).status_code == 204
    assert c1.get(f"/api/v1/coffees/{coffee_id}").json()["bags"][0]["remaining_weight_g"] == 230.0
