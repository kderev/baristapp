"""Tests for Phase 3 Personal Progression: Stats, Taste Profile, Wrapped, Recipes, Maintenance, Academy, and Discovery."""

from __future__ import annotations

from datetime import UTC, datetime


def test_stats_taste_profile_and_wrapped_honesty(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Empty state: zero fabricated metrics, insufficient taste data flagged clearly
    empty_stats = c.get("/api/v1/stats/overview").json()
    assert empty_stats["total_extractions"] == 0
    assert empty_stats["avg_rating"] is None

    empty_taste = c.get("/api/v1/stats/taste-profile").json()
    assert empty_taste["sample_size"] == 0
    assert empty_taste["sufficient_data"] is False

    empty_wrap = c.get("/api/v1/stats/wrapped", params={"year": datetime.now(UTC).year}).json()
    assert empty_wrap["has_data"] is False

    # Add coffee + 3 rated extractions
    coffee = c.post(
        "/api/v1/coffees",
        json={
            "name": "Ethiopia Gedeb",
            "roaster": "Lomi",
            "origin_country": "Ethiopia",
            "process": "Washed",
            "roast_level": "light_medium",
            "initial_bag": {"initial_weight_g": 250.0, "price": 15.0, "status": "active"},
        },
        headers=h,
    ).json()
    bag_id = coffee["bags"][0]["id"]

    for rating in (8.0, 8.5, 9.0):
        c.post(
            "/api/v1/extractions",
            json={
                "coffee_id": coffee["id"],
                "coffee_bag_id": bag_id,
                "dose_g": 18.0,
                "yield_g": 40.0,
                "duration_s": 28.0,
                "tasting": {
                    "overall_rating": rating,
                    "acidity": 4,
                    "sweetness": 4,
                    "body": 3,
                    "balance": 5,
                    "aromas": [{"category": "citrus", "descriptor": "Bergamote", "intensity": 3}],
                },
            },
            headers=h,
        )

    stats = c.get("/api/v1/stats/overview").json()
    assert stats["total_extractions"] == 3
    assert stats["total_grams_brewed"] == 54.0
    assert stats["avg_rating"] == 8.5
    assert stats["rating_consistency_stddev"] is not None
    assert stats["top_origins"][0]["name"] == "Ethiopia"

    taste = c.get("/api/v1/stats/taste-profile").json()
    assert taste["sample_size"] == 3
    assert taste["sufficient_data"] is True
    assert taste["preferred_origins"][0]["label"] == "Ethiopia"
    assert taste["preferred_aromas"][0]["category"] == "citrus"

    wrap = c.get("/api/v1/stats/wrapped", params={"year": datetime.now(UTC).year}).json()
    assert wrap["has_data"] is True
    assert wrap["top_coffee"] == "Ethiopia Gedeb"
    assert wrap["top_aroma"] == "Bergamote"


def test_recipes_maintenance_academy_and_discovery(auth_client, second_user_client) -> None:
    c1, csrf1 = auth_client
    c2, _csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}

    # Recipes: built-in library has 15 curated recipes
    recipes = c1.get("/api/v1/recipes").json()
    assert len(recipes) >= 15

    # Convert an extraction into a personal recipe
    ext = c1.post(
        "/api/v1/extractions",
        json={
            "dose_g": 18.0,
            "yield_g": 38.0,
            "duration_s": 27.0,
            "tasting": {"overall_rating": 6.0, "acidity_quality": "unpleasant_sharp"},
        },
        headers=h1,
    ).json()
    personal_recipe = c1.post(f"/api/v1/recipes/from-extraction/{ext['id']}", headers=h1)
    assert personal_recipe.status_code == 201
    r_id = personal_recipe.json()["id"]
    # Isolation: user 2 doesn't see user 1's personal recipe
    assert all(r["id"] != r_id for r in c2.get("/api/v1/recipes").json())

    # Maintenance: shot-count schedule triggers due immediately after 1 shot
    sched = c1.post(
        "/api/v1/maintenance/schedules",
        json={
            "task_type": "shower_screen",
            "title": "Nettoyage douchette",
            "equipment_kind": "machine",
            "interval_extractions": 1,
        },
        headers=h1,
    )
    assert sched.status_code == 201
    sched_id = sched.json()["id"]

    # Log one more extraction after schedule creation -> schedule becomes due!
    c1.post("/api/v1/extractions", json={"dose_g": 18.0, "yield_g": 36.0}, headers=h1)
    due_list = c1.get("/api/v1/maintenance/schedules").json()
    assert due_list[0]["is_due"] is True

    # Logging maintenance resets due state
    log_resp = c1.post(
        "/api/v1/maintenance/logs",
        json={
            "schedule_id": sched_id,
            "task_type": "shower_screen",
            "title": "Nettoyage douchette",
            "equipment_kind": "machine",
        },
        headers=h1,
    )
    assert log_resp.status_code == 201
    assert c1.get("/api/v1/maintenance/schedules").json()[0]["is_due"] is False

    # Academy: detects sharp acidity defect and recommends relevant lessons + grades quiz
    academy = c1.get("/api/v1/academy/lessons").json()
    assert academy["total_lessons"] >= 6
    assert len(academy["recommended"]) >= 1

    quiz_res = c1.post(
        "/api/v1/academy/lessons/ratio-and-scale/submit-quiz",
        json={"answers": [1]},
        headers=h1,
    )
    assert quiz_res.status_code == 200
    assert quiz_res.json()["passed"] is True
    assert c1.get("/api/v1/academy/lessons").json()["completed_lessons"] == 1

    # Discovery: match + explore modes + save to wishlist (zero commercial invention)
    disc_match = c1.get("/api/v1/discovery", params={"mode": "match"}).json()
    disc_explore = c1.get("/api/v1/discovery", params={"mode": "explore"}).json()
    assert len(disc_match["recommendations"]) == 5
    assert len(disc_explore["recommendations"]) == 5
    first_id = disc_match["recommendations"][0]["id"]
    wish = c1.post(f"/api/v1/discovery/wishlist/{first_id}", headers=h1)
    assert wish.status_code == 201
    assert wish.json()["status"] == "wishlist"
