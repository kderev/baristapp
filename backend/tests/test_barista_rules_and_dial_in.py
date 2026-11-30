"""Tests for deterministic barista rules (AI-free) and guided dial-in sessions."""

from __future__ import annotations


def test_deterministic_barista_rules_domain_rigor(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # Setup grinder with specific unit ("clics") and coffee
    grinder = c.post(
        "/api/v1/equipment/grinders",
        json={
            "brand": "Kingrinder",
            "model": "K2",
            "grinder_type": "manual",
            "adjustment_type": "stepped",
            "adjustment_unit": "clics",
        },
        headers=h,
    ).json()

    coffee = c.post(
        "/api/v1/coffees",
        json={
            "name": "Ethiopia Worka",
            "roast_level": "medium",
            "initial_bag": {"initial_weight_g": 250.0, "status": "active"},
        },
        headers=h,
    ).json()

    # 1. No tasting evaluation -> never guess from time alone (even if duration is 19s!)
    unrated = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "grinder_id": grinder["id"],
            "grind_setting": "45",
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 19.0,
        },
        headers=h,
    ).json()
    rec_unrated = c.get(f"/api/v1/extractions/{unrated['id']}/recommendation").json()
    assert rec_unrated["engine"] == "deterministic_rules_v1"
    assert rec_unrated["variable_to_change"] == "log_tasting"

    # 2. High taste satisfaction (9/10) even with unconventional time (20s) -> keep_recipe!
    loved_turbo = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "grinder_id": grinder["id"],
            "grind_setting": "52",
            "dose_g": 18.0,
            "yield_g": 45.0,
            "duration_s": 20.0,
            "tasting": {"overall_rating": 9.0, "acidity_quality": "pleasant_fruity"},
        },
        headers=h,
    ).json()
    rec_loved = c.get(f"/api/v1/extractions/{loved_turbo['id']}/recommendation").json()
    assert rec_loved["variable_to_change"] == "keep_recipe"

    # 3. Sharp acidity on medium roast -> grind_finer citing the user's K2 unit ("clics")
    sour_shot = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "grinder_id": grinder["id"],
            "grind_setting": "44",
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 21.0,
            "tasting": {"overall_rating": 6.0, "acidity": 4, "acidity_quality": "unpleasant_sharp"},
        },
        headers=h,
    ).json()
    rec_sour = c.get(f"/api/v1/extractions/{sour_shot['id']}/recommendation").json()
    assert rec_sour["variable_to_change"] == "grind_finer"
    assert "clics" in rec_sour["action"]
    assert "Kingrinder K2" in rec_sour["action"]
    assert len(rec_sour["keep_constant"]) >= 2

    # 4. Simultaneous sharp acidity + harsh bitterness -> puck_prep (possible channeling)
    channeling_shot = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 24.0,
            "tasting": {
                "overall_rating": 5.0,
                "acidity_quality": "unpleasant_sharp",
                "bitterness_quality": "excessive_harsh",
            },
        },
        headers=h,
    ).json()
    rec_chan = c.get(f"/api/v1/extractions/{channeling_shot['id']}/recommendation").json()
    assert rec_chan["variable_to_change"] == "puck_prep"

    # 5. Harsh bitterness on long ratio (1:2.8) -> yield_shorter
    bitter_long = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "dose_g": 18.0,
            "yield_g": 50.0,
            "duration_s": 34.0,
            "tasting": {"overall_rating": 5.5, "bitterness_quality": "excessive_harsh"},
        },
        headers=h,
    ).json()
    rec_bitter = c.get(f"/api/v1/extractions/{bitter_long['id']}/recommendation").json()
    assert rec_bitter["variable_to_change"] == "yield_shorter"


def test_filter_brew_rules_avoid_espresso_assumptions(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    coffee = c.post(
        "/api/v1/coffees",
        json={
            "name": "Kenya Nyeri Washed",
            "roast_level": "light",
            "initial_bag": {"initial_weight_g": 250.0, "status": "active"},
        },
        headers=h,
    ).json()

    # Standard V60 15g -> 250g (ratio 1:16.7) with harsh bitterness must recommend
    # grind_coarser (NOT espresso's ratio >= 2.4 yield_shorter -5g rule).
    bitter_v60 = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "method": "v60",
            "dose_g": 15.0,
            "yield_g": 250.0,
            "duration_s": 195.0,
            "tasting": {"overall_rating": 5.5, "bitterness_quality": "excessive_harsh"},
        },
        headers=h,
    ).json()
    rec_bitter = c.get(f"/api/v1/extractions/{bitter_v60['id']}/recommendation").json()
    assert rec_bitter["variable_to_change"] == "grind_coarser"
    assert "galette" not in rec_bitter["action"].lower()
    assert "wdt" not in rec_bitter["action"].lower()

    # Simultaneous sharp acidity + harsh bitterness on V60 must talk about pouring/bed,
    # never WDT / tamping / galette.
    uneven_v60 = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee["id"],
            "method": "v60",
            "dose_g": 15.0,
            "yield_g": 250.0,
            "duration_s": 180.0,
            "tasting": {
                "overall_rating": 5.0,
                "acidity_quality": "unpleasant_sharp",
                "bitterness_quality": "excessive_harsh",
            },
        },
        headers=h,
    ).json()
    rec_uneven = c.get(f"/api/v1/extractions/{uneven_v60['id']}/recommendation").json()
    assert rec_uneven["variable_to_change"] == "puck_prep"
    assert "wdt" not in rec_uneven["action"].lower()
    assert "galette" not in rec_uneven["action"].lower()
    assert "tassage" not in rec_uneven["action"].lower()
    assert "versement" in rec_uneven["action"].lower()


def test_dial_in_session_lifecycle_and_isolation(auth_client, second_user_client) -> None:
    c1, csrf1 = auth_client
    c2, csrf2 = second_user_client
    h1 = {"X-CSRF-Token": csrf1}
    h2 = {"X-CSRF-Token": csrf2}

    coffee = c1.post(
        "/api/v1/coffees",
        json={
            "name": "Colombia Pink Bourbon",
            "roast_level": "light_medium",
            "initial_bag": {"initial_weight_g": 250.0, "status": "active"},
        },
        headers=h1,
    ).json()
    bag_id = coffee["bags"][0]["id"]

    # Create dial-in session
    created = c1.post(
        "/api/v1/dial-in",
        json={
            "coffee_id": coffee["id"],
            "coffee_bag_id": bag_id,
            "method": "espresso",
            "starting_dose_g": 18.0,
            "starting_yield_g": 36.0,
            "starting_grind_setting": "44",
            "goal_notes": "Mettre en valeur les notes d'agrumes sans acidité agressive",
        },
        headers=h1,
    )
    assert created.status_code == 201, created.text
    session_id = created.json()["id"]

    # Dashboard shows active dial-in session
    dash = c1.get("/api/v1/dashboard/today").json()
    assert dash["active_dial_in_session_id"] == session_id
    assert dash["today_recommendation"] is None  # Still zero extractions -> no invented rec!

    # Step 1: sour shot -> recommendation suggests extending yield (light roast + 1:2 ratio)
    step1 = c1.post(
        f"/api/v1/dial-in/{session_id}/steps",
        json={
            "variable_changed": "baseline",
            "change_notes": "Premier essai de référence",
            "extraction": {
                "dose_g": 18.0,
                "yield_g": 36.0,
                "duration_s": 25.0,
                "grind_setting": "44",
                "tasting": {"overall_rating": 6.5, "acidity_quality": "unpleasant_sharp"},
            },
        },
        headers=h1,
    )
    assert step1.status_code == 201, step1.text
    s1_data = step1.json()
    assert len(s1_data["steps"]) == 1
    assert s1_data["latest_recommendation"]["variable_to_change"] == "yield_longer"

    # Pause & resume session
    paused = c1.patch(f"/api/v1/dial-in/{session_id}", json={"status": "paused"}, headers=h1)
    assert paused.status_code == 200
    assert paused.json()["status"] == "paused"

    # Step 2: longer yield (44g) -> user loves it (9/10) -> auto-resumes session & recommends keep_recipe
    step2 = c1.post(
        f"/api/v1/dial-in/{session_id}/steps",
        json={
            "variable_changed": "yield_g",
            "change_notes": "Allongé à 44g même mouture",
            "extraction": {
                "dose_g": 18.0,
                "yield_g": 44.0,
                "duration_s": 29.0,
                "grind_setting": "44",
                "tasting": {"overall_rating": 9.0, "acidity_quality": "pleasant_fruity"},
            },
        },
        headers=h1,
    )
    assert step2.status_code == 201
    s2_data = step2.json()
    assert s2_data["status"] == "active"
    assert len(s2_data["steps"]) == 2
    assert s2_data["latest_recommendation"]["variable_to_change"] == "keep_recipe"
    best_ext_id = s2_data["steps"][1]["extraction_id"]

    # Complete dial-in and set step 2 as reference recipe
    completed = c1.patch(
        f"/api/v1/dial-in/{session_id}",
        json={"status": "completed", "reference_extraction_id": best_ext_id},
        headers=h1,
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "completed"
    assert completed.json()["completed_at"] is not None
    assert c1.get(f"/api/v1/extractions/{best_ext_id}").json()["is_reference"] is True

    # Cross-user isolation: user 2 cannot see or touch user 1's dial-in session
    assert c2.get("/api/v1/dial-in").json() == []
    assert c2.get(f"/api/v1/dial-in/{session_id}").status_code == 404
    assert c2.delete(f"/api/v1/dial-in/{session_id}", headers=h2).status_code == 404

    # Deleting dial-in session MUST NOT delete underlying logged extractions
    assert c1.delete(f"/api/v1/dial-in/{session_id}", headers=h1).status_code == 204
    assert c1.get(f"/api/v1/extractions/{best_ext_id}").status_code == 200
