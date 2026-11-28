"""Coffee catalog, bags/lots separation, repurchase, deletion safety, and multi-user isolation tests."""

from __future__ import annotations


def test_coffee_bags_repurchase_and_deletion_preserves_extractions(
    auth_client, second_user_client
) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    # Create coffee with initial bag
    created = c1.post(
        "/api/v1/coffees",
        json={
            "name": "Ethiopia Yirgacheffe Worka",
            "roaster": "Lomi",
            "origin_country": "Ethiopia",
            "region": "Yirgacheffe",
            "process": "Washed",
            "roast_level": "light_medium",
            "advertised_notes": ["Bergamote", "Jasmin", "Citron"],
            "status": "active",
            "is_favorite": True,
            "initial_bag": {
                "roast_date": "2026-11-15",
                "initial_weight_g": 250.0,
                "price": 15.5,
                "currency": "EUR",
                "status": "active",
            },
        },
        headers=h1,
    )
    assert created.status_code == 201, created.text
    coffee = created.json()
    coffee_id = coffee["id"]
    bag1_id = coffee["bags"][0]["id"]
    assert coffee["bags"][0]["remaining_weight_g"] == 250.0

    # User 2 must NOT see or touch User 1's coffee or bag
    assert c2.get("/api/v1/coffees").json() == []
    assert c2.get(f"/api/v1/coffees/{coffee_id}").status_code == 404
    assert (
        c2.patch(f"/api/v1/coffees/{coffee_id}", json={"name": "Hacked"}, headers=h2).status_code
        == 404
    )
    assert c2.delete(f"/api/v1/coffees/{coffee_id}", headers=h2).status_code == 404
    assert (
        c2.patch(
            f"/api/v1/coffees/bags/{bag1_id}", json={"remaining_weight_g": 0}, headers=h2
        ).status_code
        == 404
    )

    # Log an extraction on bag 1
    ext = c1.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee_id,
            "coffee_bag_id": bag1_id,
            "dose_g": 18.0,
            "yield_g": 40.0,
            "duration_s": 29.0,
        },
        headers=h1,
    )
    assert ext.status_code == 201
    ext_id = ext.json()["id"]

    # Finish bag 1 and repurchase a second bag without losing history
    assert (
        c1.patch(
            f"/api/v1/coffees/bags/{bag1_id}",
            json={"status": "finished", "remaining_weight_g": 0},
            headers=h1,
        ).status_code
        == 200
    )
    assert (
        c1.patch(
            f"/api/v1/coffees/{coffee_id}", json={"status": "finished"}, headers=h1
        ).status_code
        == 200
    )

    bag2 = c1.post(
        f"/api/v1/coffees/{coffee_id}/bags",
        json={
            "roast_date": "2026-11-26",
            "initial_weight_g": 500.0,
            "price": 28.0,
            "currency": "EUR",
            "status": "active",
        },
        headers=h1,
    )
    assert bag2.status_code == 201

    refreshed = c1.get(f"/api/v1/coffees/{coffee_id}").json()
    assert refreshed["status"] == "active"
    assert len(refreshed["bags"]) == 2
    assert refreshed["total_remaining_g"] == 500.0

    # Search and filter
    search_hits = c1.get(
        "/api/v1/coffees", params={"search": "Yirgacheffe", "favorite_only": True}
    ).json()
    assert len(search_hits) == 1

    # Deleting the coffee must NOT delete the logged extraction
    assert c1.delete(f"/api/v1/coffees/{coffee_id}", headers=h1).status_code == 204
    kept = c1.get(f"/api/v1/extractions/{ext_id}")
    assert kept.status_code == 200
    assert kept.json()["coffee_id"] is None
    assert kept.json()["coffee_name_snapshot"] == "Ethiopia Yirgacheffe Worka"
