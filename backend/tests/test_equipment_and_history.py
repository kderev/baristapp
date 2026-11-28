"""Equipment management, onboarding, grinder non-comparability, and history preservation tests."""

from __future__ import annotations


def test_onboarding_and_equipment_history_preservation(auth_client) -> None:
    c, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}

    # Complete onboarding with user's initial equipment
    onboard = c.post(
        "/api/v1/profile/onboarding",
        json={
            "display_name": "Kevin",
            "experience_level": "amateur",
            "goals": ["improve_espresso", "understand_parameters"],
            "preferred_methods": ["espresso"],
            "preferred_drinks": ["espresso", "flat_white"],
            "aroma_preferences": ["citrus", "fruity", "floral"],
            "preferred_roast_levels": ["light_medium", "medium"],
            "machine": {
                "brand": "De'Longhi",
                "model": "La Specialista Arte EC9155",
                "machine_type": "espresso_semi_auto",
                "portafilter_diameter_mm": 51,
            },
            "grinder": {
                "brand": "Kingrinder",
                "model": "K2",
                "grinder_type": "manual",
                "adjustment_type": "stepped",
                "adjustment_unit": "clics",
            },
            "accessories": [{"name": "WDT 0.35mm", "category": "wdt"}],
        },
        headers=headers,
    )
    assert onboard.status_code == 200, onboard.text
    assert onboard.json()["onboarding_completed"] is True

    machines = c.get("/api/v1/equipment/machines").json()
    grinders = c.get("/api/v1/equipment/grinders").json()
    accessories = c.get("/api/v1/equipment/accessories").json()
    assert len(machines) == 1
    assert machines[0]["portafilter_diameter_mm"] == 51
    assert len(grinders) == 1
    assert grinders[0]["adjustment_unit"] == "clics"
    assert len(accessories) == 1

    machine_id = machines[0]["id"]
    k2_id = grinders[0]["id"]

    # Log an extraction using the K2 grinder
    ext = c.post(
        "/api/v1/extractions",
        json={
            "machine_id": machine_id,
            "grinder_id": k2_id,
            "grind_setting": "42",
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 27.0,
            "accessory_ids": [accessories[0]["id"]],
        },
        headers=headers,
    )
    assert ext.status_code == 201
    ext_id = ext.json()["id"]
    assert ext.json()["grinder_name_snapshot"] == "Kingrinder K2"
    assert ext.json()["grinder_unit_snapshot"] == "clics"

    # Grinder settings history reflects the extraction
    history = c.get(f"/api/v1/equipment/grinders/{k2_id}/settings-history")
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["grind_setting"] == "42"

    # User buys a new DF54 grinder and archives the K2
    df54 = c.post(
        "/api/v1/equipment/grinders",
        json={
            "brand": "DF",
            "model": "DF54",
            "grinder_type": "electric_single_dose",
            "burr_type": "flat",
            "burr_diameter_mm": 54.0,
            "adjustment_type": "stepless",
            "adjustment_unit": "dial",
            "is_default": True,
        },
        headers=headers,
    )
    assert df54.status_code == 201
    df54_id = df54.json()["id"]

    arch = c.patch(
        f"/api/v1/equipment/grinders/{k2_id}", json={"is_archived": True}, headers=headers
    )
    assert arch.status_code == 200

    # Prefill must NOT copy the K2's "42 clics" setting onto the DF54!
    prefill = c.get("/api/v1/extractions/prefill")
    assert prefill.status_code == 200
    assert prefill.json()["grinder_id"] == df54_id
    assert prefill.json()["grind_setting"] is None

    # Deleting the machine and K2 grinder must NEVER delete or corrupt the historical extraction
    assert c.delete(f"/api/v1/equipment/machines/{machine_id}", headers=headers).status_code == 204
    assert c.delete(f"/api/v1/equipment/grinders/{k2_id}", headers=headers).status_code == 204

    preserved = c.get(f"/api/v1/extractions/{ext_id}")
    assert preserved.status_code == 200
    data = preserved.json()
    assert data["machine_id"] is None
    assert data["grinder_id"] is None
    assert data["machine_name_snapshot"] == "De'Longhi La Specialista Arte EC9155"
    assert data["grinder_name_snapshot"] == "Kingrinder K2"
    assert data["grind_setting"] == "42"
