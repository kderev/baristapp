"""Taste-first, history-aware recommendations and their API integration."""

from datetime import UTC, datetime, timedelta

import pytest

from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction, TastingEvaluation
from app.schemas.dial_in import BaristaRecommendation
from app.services.barista_rules import generate_barista_recommendation as recommend

BREWED = datetime(2026, 12, 15, 10, tzinfo=UTC)
SOUR = {"acidity_quality": "unpleasant_sharp"}
BITTER = {"bitterness_quality": "excessive_harsh"}


def shot(rating=5, taste=None, **changes):
    values = dict(
        method="espresso",
        extracted_at=BREWED,
        grinder_id="mill",
        grind_setting="44",
        dose_g=18,
        yield_g=36,
        duration_s=27,
        timer_convention="pump_start",
        tasting=TastingEvaluation(overall_rating=rating, **(taste or {})),
    )
    return Extraction(**(values | changes))


def test_legacy_call_and_snapshot_with_partial_data():
    rec = recommend(Extraction(method="espresso", dose_g=0, duration_s=0))
    assert rec.engine == "deterministic_rules_v1"
    assert rec.variable_to_change == "log_tasting"
    legacy = rec.model_dump(exclude={"next_target", "context_note"})
    assert BaristaRecommendation.model_validate(legacy).context_note is None
    assert recommend(shot(0, dose_g=0, duration_s=0)).variable_to_change == "log_tasting"


@pytest.mark.parametrize("old,new", [(SOUR, BITTER), ({"mouthfeel": "astringent_dry"}, SOUR)])
def test_overshoot_is_relative_and_never_crosses_grinder_scales(old, new):
    prev = shot(5, old, grind_setting="A7")
    current = shot(6, new, grind_setting="B1")
    rec = recommend(current, previous_extractions=[prev], locale="en")
    assert rec.variable_to_change == "grind_between"
    assert "halfway" in rec.action and "A7" in rec.action and "B1" in rec.action
    assert rec.keep_constant == ["Dose (18 g)", "Yield (36 g)"]
    for grinder_id in ("other", None):
        current.grinder_id = grinder_id
        assert recommend(current, previous_extractions=[prev]).variable_to_change != "grind_between"


def test_yield_overshoot_and_progress_then_plateau():
    prev = shot(5, SOUR)
    rec = recommend(shot(6, BITTER, yield_g=44), previous_extractions=[prev])
    assert rec.variable_to_change == "yield_shorter"
    assert "mi-chemin" in rec.action and "44 → 40 g" in rec.next_target
    better = recommend(shot(5.5, SOUR, yield_g=40), previous_extractions=[prev])
    assert "5 → 5.5/10" in better.context_note
    assert "40 → 42–43 g" in better.next_target
    for rating in (4, 5):
        stalled = recommend(shot(rating, SOUR, yield_g=40), previous_extractions=[prev])
        assert stalled.variable_to_change == "grind_finer"
        assert "Pas de gain" in stalled.context_note


def test_grind_progress_scales_back_and_stalled_grind_switches_variable():
    prev = shot(5, SOUR, grind_setting="40", duration_s=10)
    rec = recommend(shot(6, SOUR, duration_s=14), previous_extractions=[prev], locale="en")
    assert "40 → 44" in rec.context_note and "smaller" in rec.context_note
    assert "micro-step" in rec.action
    assert (
        recommend(shot(5, SOUR), previous_extractions=[prev]).variable_to_change == "yield_longer"
    )


@pytest.mark.parametrize(
    "taste,seconds,direction", [(SOUR, 15, "grind_finer"), (BITTER, 45, "grind_coarser")]
)
def test_extreme_flow_scales_step_without_inventing_grind_direction(taste, seconds, direction):
    grinder = Grinder(
        brand="Test", model="Mill", adjustment_type="stepped", adjustment_unit="clics"
    )
    current = shot(5, taste, duration_s=seconds)
    rec = recommend(current, grinder=grinder)
    assert rec.variable_to_change == direction
    assert "Test Mill" in rec.action and "44" in rec.action and "2–3 clics" in rec.action
    assert "Dose (18 g)" in rec.keep_constant and "Poids en tasse (36 g)" in rec.keep_constant
    assert not any("Mouture" in item for item in rec.keep_constant)
    gentle = recommend(current, coffee=Coffee(process="Honey"), grinder=grinder)
    assert "2–3" not in gentle.action and "Honey" in gentle.context_note


@pytest.mark.parametrize(
    "method,limit", [("espresso", 5), ("ristretto", 5), ("chemex", 3), ("v60", 3)]
)
def test_freshness_uses_brew_date_and_machine_capability(method, limit):
    current = shot(5, SOUR, method=method)
    machine = Machine(has_preinfusion=True)
    for days in (-1, limit - 1, limit):
        bag = CoffeeBag(roast_date=BREWED.date() - timedelta(days=days))
        rec = recommend(current, bag=bag, machine=machine)
        if days == limit - 1:
            assert "CO₂" in rec.context_note
            assert ("préinfusion" in rec.context_note) == (limit == 5)
            assert "repos" in recommend(current, bag=bag).context_note
        else:
            assert rec.context_note is None


@pytest.mark.parametrize("field,days", [("roast_date", 35), ("opened_date", 21)])
def test_reference_drift_at_same_grind_and_old_bag(field, days):
    ref = shot(9, is_reference=True, duration_s=30)
    bag = CoffeeBag(**{field: BREWED.date() - timedelta(days=days)})
    current = shot(5, {"finish_length": 1}, duration_s=15)
    rec = recommend(current, bag=bag, reference_extraction=ref)
    assert "référence" in rec.context_note and "30 → 15 s" in rec.context_note
    assert "9 → 5/10" in rec.context_note and str(days) in rec.context_note
    assert rec.variable_to_change == "grind_finer"
    current.grinder_id = "another"
    assert recommend(current, reference_extraction=ref).context_note is None


@pytest.mark.parametrize("roast", ["dark", "medium_dark"])
def test_roast_and_recorded_temperature_control(roast):
    coffee = Coffee(roast_level=roast)
    machine = Machine(temperature_options=["medium", "high"])
    current = shot(5, BITTER, temperature_label="high", preinfusion_s=6)
    rec = recommend(current, coffee=coffee, machine=machine)
    assert rec.variable_to_change == "temperature_down"
    assert "high" in rec.next_target and "Préinfusion (6 s)" in rec.keep_constant
    assert "Mouture (44)" in rec.keep_constant
    assert recommend(current, coffee=coffee).variable_to_change == "grind_coarser"
    current.yield_g = 48
    assert recommend(current, coffee=coffee, machine=machine).variable_to_change == "yield_shorter"
    light = recommend(shot(6, SOUR), coffee=Coffee(roast_level="light_medium"))
    assert "36 → 40–42 g" in light.next_target and "1:2.3" in light.next_target


@pytest.mark.parametrize("key", ["intensity", "body", "sweetness", "balance", "finish_length"])
def test_low_rating_and_flat_or_weak_long_cup_are_not_called_balanced(key):
    rec = recommend(shot(4, {key: 2}, yield_g=52))
    assert rec.variable_to_change == "yield_shorter"
    assert "équilibrée" not in rec.why
    assert "52 → 47–49 g" in rec.next_target
    assert recommend(shot(5)).variable_to_change == "log_tasting"


@pytest.mark.parametrize("method", ["french_press", "cold_brew", "aeropress"])
def test_immersion_recommends_steep_time_and_agitation(method):
    rec = recommend(shot(6, SOUR, method=method, duration_s=240), locale="en")
    assert rec.variable_to_change == "steep_longer" and "steep" in rec.action
    assert "puck" not in rec.model_dump_json() and "bed" not in rec.model_dump_json()
    assert recommend(shot(5, BITTER, method=method)).variable_to_change == "steep_shorter"
    mixed = recommend(shot(5, SOUR | BITTER, method=method))
    assert "remuez" in mixed.action and "versement" not in mixed.action


def test_moka_and_loved_recipe():
    assert "moka" in recommend(shot(5, BITTER, method="moka")).action
    kept = recommend(shot(8, duration_s=10, is_reference=True), previous_extractions=[shot(6)])
    assert kept.variable_to_change == "keep_recipe"
    assert "6 → 8/10" in kept.context_note and "Marquez" not in kept.action


def test_shared_recommendations_filter_history_and_load_the_logged_bag(
    auth_client, second_user_client
):
    client, csrf = auth_client
    other, _ = second_user_client
    headers = {"X-CSRF-Token": csrf}

    def post(path, **payload):
        response = client.post("/api/v1/" + path, json=payload, headers=headers)
        assert response.is_success, response.text
        return response.json()

    coffee = post(
        "coffees", name="Lot", initial_bag={"roast_date": "2026-12-13", "status": "active"}
    )
    mill = post("equipment/grinders", brand="Test", model="Mill", grinder_type="manual")
    params = dict(
        coffee_id=coffee["id"],
        coffee_bag_id=coffee["bags"][0]["id"],
        dose_g=18,
        yield_g=36,
        grind_setting="44",
        grinder_id=mill["id"],
    )

    def log(day, rating, seconds, **kw):
        return post(
            "extractions",
            **params,
            extracted_at=f"2026-12-{day}T08:00:00Z",
            duration_s=seconds,
            tasting={"overall_rating": rating, **(SOUR if rating < 7 else {})},
            **kw,
        )

    ref = log(13, 8, 30, is_reference=True)
    log(14, 10, 28)
    log(14, 10, 180, method="v60", is_reference=True)
    current = log(15, 5, 15)
    url = f"/api/v1/extractions/{current['id']}/recommendation"
    assert other.get(url).status_code == 404
    rec = client.get(url).json()
    assert "30 → 15 s" in rec["context_note"] and "J+2" in rec["context_note"]
    assert client.get("/api/v1/dashboard/today").json()["today_recommendation"] == rec
    answer = post("ai/coach/ask", message="Que changer ?")["messages"][-1]["content"]
    assert rec["context_note"] in answer and rec["next_target"] in answer
    # Reading an older extraction must never bring future attempts into its advice.
    assert (
        client.get(f"/api/v1/extractions/{ref['id']}/recommendation").json()["context_note"] is None
    )
    session = post("dial-in", coffee_id=coffee["id"], method="french_press")
    path = f"dial-in/{session['id']}/steps"
    first = post(path, extraction=dict(**params, tasting=SOUR))
    assert first["latest_recommendation"]["variable_to_change"] == "steep_longer"
    post("extractions", **params, method="french_press", tasting=BITTER)
    second = post(path, extraction=params | {"yield_g": 42, "tasting": BITTER})
    assert "mi-chemin" in second["latest_recommendation"]["action"]
    assert second["steps"][0]["recommendation"] == first["latest_recommendation"]


def test_best_prior_recipe_is_a_fallback_with_no_grinder_assumption(auth_client):
    client, csrf = auth_client
    headers = {"X-CSRF-Token": csrf}
    coffee_id = client.post("/api/v1/coffees", json={"name": "B"}, headers=headers).json()["id"]

    def log(rating, duration):
        response = client.post(
            "/api/v1/extractions",
            headers=headers,
            json={
                "coffee_id": coffee_id,
                "dose_g": 18,
                "yield_g": 36,
                "duration_s": duration,
                "tasting": {"overall_rating": rating},
            },
        )
        return response.json()["id"]

    log(8.5, 33)
    log(7, 27)
    current = log(4, 20)
    rec = client.get(f"/api/v1/extractions/{current}/recommendation").json()
    assert "Meilleure tasse précédente" in rec["context_note"]
    assert "33 → 20 s" in rec["context_note"]
    assert "8.5 → 4/10" in rec["context_note"]
    assert "mouture" not in rec["context_note"]
