"""Comprehensive tests for the Coffee Budget module: exact Decimal cup costing,
direct vs full (amortized) cost, catalog auto-sync, cafe savings, equipment ROI,
budget targets/alerts/history, CSV formula-safe export, and multi-user isolation.
"""

from __future__ import annotations

from datetime import date


def test_budget_exact_cup_cost_direct_vs_full_and_autosync(auth_client, second_user_client) -> None:
    c, csrf = auth_client
    c2, _csrf2 = second_user_client
    h = {"X-CSRF-Token": csrf}

    # 1. Add equipment with purchase prices -> auto-syncs into budget_expenses
    machine = c.post(
        "/api/v1/equipment/machines",
        json={
            "brand": "De'Longhi",
            "model": "La Specialista Arte EC9155",
            "purchase_price": 500.0,
            "amortization_shots": 1000,
            "is_default": True,
        },
        headers=h,
    )
    assert machine.status_code == 201
    machine_id = machine.json()["id"]

    grinder = c.post(
        "/api/v1/equipment/grinders",
        json={
            "brand": "Kingrinder",
            "model": "K2",
            "purchase_price": 100.0,
            "amortization_shots": 1000,
            "adjustment_unit": "clics",
            "is_default": True,
        },
        headers=h,
    )
    assert grinder.status_code == 201
    grinder_id = grinder.json()["id"]

    # 2. Add coffee with 250g bag at 12.00 EUR -> auto-syncs into budget_expenses
    coffee = c.post(
        "/api/v1/coffees",
        json={
            "name": "Colombia Huila",
            "roaster": "Lomi",
            "origin_country": "Colombie",
            "initial_bag": {
                "initial_weight_g": 250.0,
                "price": 12.0,
                "purchase_date": date.today().isoformat(),
                "status": "active",
            },
        },
        headers=h,
    )
    assert coffee.status_code == 201
    coffee_id = coffee.json()["id"]
    bag_id = coffee.json()["bags"][0]["id"]

    # 3. Log extraction matching exact prompt example: 18g from 250g @ 12 EUR = 0.86 EUR + 0.20 EUR milk = 1.06 EUR direct
    # Plus amortization: 500/1000 (0.50) + 100/1000 (0.10) = 0.60 -> full_cost = 1.66 EUR!
    ext = c.post(
        "/api/v1/extractions",
        json={
            "coffee_id": coffee_id,
            "coffee_bag_id": bag_id,
            "machine_id": machine_id,
            "grinder_id": grinder_id,
            "method": "espresso",
            "drink_type": "cappuccino",
            "dose_g": 18.0,
            "yield_g": 36.0,
            "duration_s": 28.0,
            "extra_ingredients_cost": 0.20,
            "consumables_cost": 0.0,
            "tasting": {"overall_rating": 8.8},
        },
        headers=h,
    )
    assert ext.status_code == 201
    ext_data = ext.json()
    assert ext_data["estimated_cost"] == 0.86
    assert ext_data["direct_cost"] == 1.06
    assert ext_data["full_cost"] == 1.66

    # 4. Verify auto-synced expenses (3 items: machine, grinder, coffee bag) without duplicates
    expenses = c.get("/api/v1/budget/expenses").json()
    assert len(expenses) == 3
    categories = {e["category"] for e in expenses}
    assert categories == {"machine", "grinder", "coffee_beans"}

    # Re-running sync-catalog must remain idempotent (zero duplicates)
    sync_again = c.post("/api/v1/budget/sync-catalog", headers=h).json()
    assert sync_again == {"synced_bags": 0, "synced_equipment": 0}

    # 5. Add manual custom expense (milk / consumables) + test formula injection safety in CSV
    milk_exp = c.post(
        "/api/v1/budget/expenses",
        json={
            "name": "=CMD('test') Lait avoine Barista",
            "category": "milk_ingredients",
            "price": 3.20,
            "quantity": 1.0,
            "unit": "L",
            "purchase_date": date.today().isoformat(),
            "vendor": "Biocoop",
        },
        headers=h,
    )
    assert milk_exp.status_code == 201

    # 6. Configure monthly & annual budgets + custom coffee shop drink prices + savings goal
    upd = c.patch(
        "/api/v1/budget/settings",
        json={
            "monthly_budget": 100.0,
            "annual_budget": 800.0,
            "savings_goal": 200.0,
            "savings_goal_label": "Nouveau porte-filtre",
            "cafe_prices": {
                "espresso": 2.50,
                "double_espresso": 3.50,
                "cappuccino": 4.50,
                "latte": 5.00,
                "flat_white": 4.60,
                "cortado_maison": 4.00,
            },
        },
        headers=h,
    )
    assert upd.status_code == 200

    # Budget history must have recorded monthly & annual entries
    history = c.get("/api/v1/budget/history").json()
    assert len(history) == 2

    # 7. Dashboard KPIs, savings, ROI, alerts & best value coffees
    dash = c.get("/api/v1/budget/dashboard", params={"period": "month"}).json()
    assert dash["kpis"]["month_spend"] == 615.20  # 500 + 100 + 12 + 3.20
    assert dash["kpis"]["monthly_alert"] == "exceeded"
    assert dash["kpis"]["avg_direct_cup_cost"] == 1.06
    assert dash["kpis"]["avg_full_cup_cost"] == 1.66
    assert dash["kpis"]["cups_prepared"] == 1
    assert dash["kpis"]["grams_consumed"] == 18.0
    # Cappuccino cafe price 4.50 - 1.06 direct = 3.44 saved
    assert dash["cafe_comparison"]["cafe_equivalent_period"] == 4.50
    assert dash["cafe_comparison"]["savings_direct_period"] == 3.44
    assert len(dash["equipment_roi"]) == 2
    assert dash["best_value_coffees"][0]["name"] == "Colombia Huila"
    assert len(dash["cafe_comparison"]["assumptions"]) >= 4

    # 7b. Per-coffee pricing ledger (price_per_kg, real avg cup cost, total spent)
    assert len(dash["coffee_prices"]) == 1
    cp = dash["coffee_prices"][0]
    assert cp["coffee_id"] == coffee_id
    assert cp["latest_bag_price"] == 12.0
    assert cp["price_per_kg"] == 48.0
    assert cp["avg_cup_cost"] == 1.06
    assert cp["est_cup_cost_18g"] == 0.86

    # 7c. Today dashboard exposes active coffee pricing summary
    today_dash = c.get("/api/v1/dashboard/today").json()
    assert today_dash["active_coffee"]["bag_price"] == 12.0
    assert today_dash["active_coffee"]["price_per_kg"] == 48.0
    assert today_dash["active_coffee"]["estimated_cup_cost"] == 0.86

    # 7d. Updating bag price recomputes linked extraction costs & synced budget expense
    upd_bag = c.patch(
        f"/api/v1/coffees/bags/{bag_id}",
        json={"price": 15.0},
        headers=h,
    )
    assert upd_bag.status_code == 200
    updated_ext = c.get(f"/api/v1/extractions/{ext_data['id']}").json()
    assert updated_ext["estimated_cost"] == 1.08  # (18 / 250) * 15
    assert updated_ext["direct_cost"] == 1.28  # 1.08 + 0.20 milk

    # 8. CSV export neutralizes leading '=' formula injection
    csv_resp = c.get("/api/v1/budget/export/expenses.csv")
    assert csv_resp.status_code == 200
    assert "'=CMD('test') Lait avoine Barista" in csv_resp.text

    summary_csv = c.get("/api/v1/budget/export/summary.csv")
    assert summary_csv.status_code == 200
    assert "avg_direct_cup_cost" in summary_csv.text

    # 9. Multi-user isolation: second user sees zero expenses & cannot delete first user's expense
    assert c2.get("/api/v1/budget/expenses").json() == []
    del_other = c2.delete(
        f"/api/v1/budget/expenses/{milk_exp.json()['id']}",
        headers={"X-CSRF-Token": _csrf2},
    )
    assert del_other.status_code == 404
