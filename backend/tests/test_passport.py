"""Comprehensive tests for the Coffee Passport module: purchase != tasting rule,
blend origin parsing, dynamic stamp updates on deletion, producing vs roasting stats,
achievements, budget value-for-money link, recommendations, and multi-user isolation.
"""

from __future__ import annotations


def test_passport_stamps_blends_tasting_rule_and_isolation(auth_client, second_user_client) -> None:
    c, csrf = auth_client
    c2, _csrf2 = second_user_client
    h = {"X-CSRF-Token": csrf}

    # Empty state: 0 countries discovered, 25 in atlas
    empty = c.get("/api/v1/passport/overview").json()
    assert empty["discovered_count"] == 0
    assert empty["total_countries"] == 25
    assert empty["stamps"] == []

    # 1. Buying a coffee (without logging an extraction) MUST NOT unlock a stamp!
    eth = c.post(
        "/api/v1/coffees",
        json={
            "name": "Yirgacheffe Worka",
            "roaster": "Kawa",
            "roaster_country": "France",
            "origin_country": "Éthiopie",
            "varietal": "Heirloom",
            "process": "Washed",
            "initial_bag": {"initial_weight_g": 250.0, "price": 15.0, "status": "active"},
        },
        headers=h,
    ).json()
    after_purchase = c.get("/api/v1/passport/overview").json()
    assert after_purchase["discovered_count"] == 0
    assert after_purchase["stamps"] == []

    # 2. Logging an extraction unlocks Ethiopia stamp + "First Journey" achievement
    ext_eth = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": eth["id"],
            "coffee_bag_id": eth["bags"][0]["id"],
            "dose_g": 18.0,
            "yield_g": 42.0,
            "tasting": {"overall_rating": 9.2},
        },
        headers=h,
    ).json()

    after_tasting = c.get("/api/v1/passport/overview").json()
    assert after_tasting["discovered_count"] == 1
    assert after_tasting["stamps"][0]["code"] == "ET"
    assert after_tasting["stamps"][0]["first_coffee_name"] == "Yirgacheffe Worka"
    assert after_tasting["stats"]["roaster_countries"][0]["country"] == "France"
    first_journey = next(a for a in after_tasting["achievements"] if a["id"] == "first_journey")
    assert first_journey["unlocked"] is True
    # Interconnected Budget value-for-money by origin
    assert len(after_tasting["stats"]["origin_value_comparison"]) == 1
    assert after_tasting["stats"]["origin_value_comparison"][0]["code"] == "ET"

    # 3. Blends: explicit origins ("Brésil, Colombie") unlock both BR and CO; vague blend ("Blend Maison") unlocks none
    blend_explicit = c.post(
        "/api/v1/coffees",
        json={
            "name": "Espresso Signature",
            "origin_country": "Brésil, Colombie",
            "process": "Natural",
            "varietal": "Bourbon / Caturra",
        },
        headers=h,
    ).json()
    blend_vague = c.post(
        "/api/v1/coffees",
        json={"name": "Blend Mystère", "origin_country": "Assemblage maison"},
        headers=h,
    ).json()

    ext_blend = c.post(
        "/api/v1/extractions",
        json={"coffee_id": blend_explicit["id"], "dose_g": 18.0, "yield_g": 36.0},
        headers=h,
    ).json()
    c.post(
        "/api/v1/extractions",
        json={"coffee_id": blend_vague["id"], "dose_g": 18.0, "yield_g": 36.0},
        headers=h,
    )

    ov_blends = c.get("/api/v1/passport/overview").json()
    assert ov_blends["discovered_count"] == 3
    assert {s["code"] for s in ov_blends["stamps"]} == {"ET", "BR", "CO"}

    # 4. Country detail endpoint contains full documented sheet + user's tasted coffees
    et_detail = c.get("/api/v1/passport/countries/ET").json()
    assert et_detail["tasted"] is True
    assert et_detail["extraction_count"] == 1
    assert et_detail["tasted_coffees"][0]["name"] == "Yirgacheffe Worka"
    assert len(et_detail["sources"]) >= 2

    # 5. Smart recommendations exclude already-discovered origins and never invent commercial products
    recs = c.get("/api/v1/passport/recommendations").json()
    assert len(recs["recommendations"]) == 4
    rec_codes = {r["code"] for r in recs["recommendations"]}
    assert rec_codes.isdisjoint({"ET", "BR", "CO"})

    # 6. Add recommended origin directly to Wishlist
    first_rec_code = recs["recommendations"][0]["code"]
    wish = c.post(f"/api/v1/passport/countries/{first_rec_code}/wishlist", headers=h)
    assert wish.status_code == 201
    assert wish.json()["status"] == "wishlist"

    # 7. Deleting extraction updates Passport stamps dynamically and accurately
    c.delete(f"/api/v1/extractions/{ext_blend['id']}", headers=h)
    after_del = c.get("/api/v1/passport/overview").json()
    assert after_del["discovered_count"] == 1
    assert [s["code"] for s in after_del["stamps"]] == ["ET"]

    # Also deleting Ethiopia extraction returns discovered_count to 0
    c.delete(f"/api/v1/extractions/{ext_eth['id']}", headers=h)
    assert c.get("/api/v1/passport/overview").json()["discovered_count"] == 0

    # 8. Multi-user isolation
    assert c2.get("/api/v1/passport/overview").json()["discovered_count"] == 0
