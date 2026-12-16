"""Coffee Budget domain service: exact Decimal monetary math, catalog auto-sync, cup costing,
coffee-shop savings comparison, equipment ROI break-even, forecasts, and value-for-money analytics.
"""

from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.budget import (
    DEFAULT_CAFE_PRICES,
    BudgetExpense,
    BudgetHistory,
    BudgetSettings,
)
from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Accessory, Grinder, Machine
from app.models.extraction import Extraction

CENT = Decimal("0.01")


def _d(val: float | int | Decimal | None) -> Decimal:
    if val is None:
        return Decimal("0")
    return Decimal(str(val))


def _money(val: Decimal) -> float:
    return float(val.quantize(CENT, rounding=ROUND_HALF_UP))


def _ensure_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


def get_or_create_budget_settings(db: Session, user_id: str) -> BudgetSettings:
    settings = db.get(BudgetSettings, user_id)
    if settings is None:
        settings = BudgetSettings(
            user_id=user_id,
            currency="EUR",
            cafe_prices=dict(DEFAULT_CAFE_PRICES),
        )
        db.add(settings)
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            settings = db.get(BudgetSettings, user_id)
            assert settings is not None
    return settings


def infer_drink_type(method: str, drink_type: str | None = None, dose_g: float | None = None) -> str:
    """Resolve the equivalent coffee shop drink type from explicit drink_type or brew method."""
    if drink_type and drink_type.strip():
        return drink_type.strip().lower()
    m = (method or "espresso").lower()
    if m in ("espresso", "ristretto", "lungo"):
        if dose_g is not None and dose_g >= 14.0:
            return "double_espresso"
        return "espresso"
    if m == "americano":
        return "americano"
    if m == "cold_brew":
        return "cold_brew"
    if m in ("v60", "chemex", "aeropress", "french_press"):
        return "filter"
    return "espresso"


def compute_extraction_costs(
    *,
    dose_g: float | None,
    bag: CoffeeBag | None,
    machine: Machine | None,
    grinder: Grinder | None,
    extra_ingredients_cost: float | None,
    consumables_cost: float | None,
    settings: BudgetSettings | None = None,
) -> tuple[float | None, float | None, float | None, str | None]:
    """Compute exact (bean_cost, direct_cost, full_cost, currency) for a single extraction.

    - bean_cost: (dose_g / initial_weight_g) * bag.price
    - direct_cost: bean_cost + extra_ingredients_cost + consumables_cost
    - full_cost: direct_cost + optional equipment amortization per cup (machine + grinder)
    Zero-safe: returns None when inputs are missing or non-positive.
    """
    currency: str | None = None
    bean_dec: Decimal | None = None

    if (
        bag is not None
        and dose_g is not None
        and bag.price is not None
        and bag.initial_weight_g is not None
        and dose_g > 0
        and bag.price >= 0
        and bag.initial_weight_g > 0
    ):
        bean_dec = (_d(dose_g) / _d(bag.initial_weight_g)) * _d(bag.price)
        currency = bag.currency or "EUR"

    extra_dec = _d(extra_ingredients_cost) if extra_ingredients_cost is not None else Decimal("0")
    cons_dec = _d(consumables_cost) if consumables_cost is not None else Decimal("0")

    if currency and settings and currency != settings.currency and (extra_dec or cons_dec):
        return _money(bean_dec) if bean_dec is not None else None, None, None, currency
    direct_dec: Decimal | None = None
    if bean_dec is not None or extra_ingredients_cost is not None or consumables_cost is not None:
        direct_dec = (bean_dec or Decimal("0")) + extra_dec + cons_dec
        if currency is None:
            currency = settings.currency if settings else "EUR"

    # Optional equipment amortization per cup
    amort_dec = Decimal("0")
    has_amort = False
    default_m_shots = settings.default_machine_amortization_shots if settings else 1500
    default_g_shots = settings.default_grinder_amortization_shots if settings else 2500

    if machine is not None and machine.purchase_price is not None and machine.purchase_price > 0:
        shots = machine.amortization_shots or default_m_shots
        if shots > 0 and currency in (None, machine.purchase_currency):
            amort_dec += _d(machine.purchase_price) / _d(shots)
            has_amort = True
            if currency is None:
                currency = machine.purchase_currency or "EUR"

    if grinder is not None and grinder.purchase_price is not None and grinder.purchase_price > 0:
        shots = grinder.amortization_shots or default_g_shots
        if shots > 0 and currency in (None, grinder.purchase_currency):
            amort_dec += _d(grinder.purchase_price) / _d(shots)
            has_amort = True
            if currency is None:
                currency = grinder.purchase_currency or "EUR"

    full_dec: Decimal | None = None
    if direct_dec is not None:
        full_dec = direct_dec + amort_dec
    elif has_amort:
        full_dec = amort_dec

    return (
        _money(bean_dec) if bean_dec is not None else None,
        _money(direct_dec) if direct_dec is not None else None,
        _money(full_dec) if full_dec is not None else None,
        currency,
    )


def sync_bag_expense(db: Session, user_id: str, coffee: Coffee, bag: CoffeeBag) -> BudgetExpense | None:
    """Create, update, or remove the linked BudgetExpense when a CoffeeBag price changes."""
    existing = db.scalar(
        select(BudgetExpense).where(
            BudgetExpense.user_id == user_id,
            BudgetExpense.coffee_bag_id == bag.id,
        )
    )
    if existing is not None and existing.excluded:
        return None
    if bag.price is None or bag.price <= 0:
        if existing is not None:
            db.delete(existing)
        return None

    p_date = bag.purchase_date or bag.roast_date or bag.opened_date or date.today()
    qty = bag.initial_weight_g if bag.initial_weight_g and bag.initial_weight_g > 0 else 1.0
    unit = "g" if bag.initial_weight_g and bag.initial_weight_g > 0 else "bag"
    label = f"{coffee.name}" + (f" ({int(bag.initial_weight_g)}g)" if bag.initial_weight_g else "")

    if existing is None:
        existing = BudgetExpense(
            user_id=user_id,
            name=label,
            category="coffee_beans",
            price=_money(_d(bag.price)),
            currency=bag.currency or "EUR",
            quantity=qty,
            unit=unit,
            purchase_date=p_date,
            vendor=coffee.roaster,
            notes=bag.lot_notes,
            coffee_bag_id=bag.id,
        )
        db.add(existing)
    else:
        existing.name = label
        existing.price = _money(_d(bag.price))
        existing.currency = bag.currency or "EUR"
        existing.quantity = qty
        existing.unit = unit
        existing.purchase_date = p_date
        existing.vendor = coffee.roaster
        existing.notes = bag.lot_notes
        db.add(existing)
    return existing


def recompute_bag_extraction_costs(db: Session, user_id: str, bag: CoffeeBag) -> int:
    """Recompute stored extraction costs for shots linked to a bag after its price or weight changes."""
    shots = list(
        db.scalars(
            select(Extraction).where(
                Extraction.user_id == user_id,
                Extraction.coffee_bag_id == bag.id,
            )
        )
    )
    if not shots:
        return 0

    settings = get_or_create_budget_settings(db, user_id)
    machine_ids = {s.machine_id for s in shots if s.machine_id}
    grinder_ids = {s.grinder_id for s in shots if s.grinder_id}
    machines = (
        {m.id: m for m in db.scalars(select(Machine).where(Machine.id.in_(machine_ids)))}
        if machine_ids
        else {}
    )
    grinders = (
        {g.id: g for g in db.scalars(select(Grinder).where(Grinder.id.in_(grinder_ids)))}
        if grinder_ids
        else {}
    )

    for shot in shots:
        bean_c, direct_c, full_c, cur = compute_extraction_costs(
            dose_g=shot.dose_g,
            bag=bag,
            machine=machines.get(shot.machine_id) if shot.machine_id else None,
            grinder=grinders.get(shot.grinder_id) if shot.grinder_id else None,
            extra_ingredients_cost=shot.extra_ingredients_cost,
            consumables_cost=shot.consumables_cost,
            settings=settings,
        )
        shot.estimated_cost = bean_c
        shot.direct_cost = direct_c
        shot.full_cost = full_c
        shot.estimated_cost_currency = cur
        db.add(shot)
    return len(shots)


def sync_equipment_expense(
    db: Session,
    user_id: str,
    *,
    kind: str,
    equipment_id: str,
    name: str,
    price: float | None,
    currency: str = "EUR",
    purchase_date: date | None = None,
    vendor: str | None = None,
    amortization_shots: int | None = None,
) -> BudgetExpense | None:
    """Create or update a linked BudgetExpense for a Machine, Grinder, or Accessory with price."""
    fk_col = {
        "machine": BudgetExpense.machine_id,
        "grinder": BudgetExpense.grinder_id,
        "accessory": BudgetExpense.accessory_id,
    }[kind]
    existing = db.scalar(
        select(BudgetExpense).where(BudgetExpense.user_id == user_id, fk_col == equipment_id)
    )
    if existing is not None and existing.excluded:
        return None
    if price is None or price <= 0:
        if existing is not None:
            db.delete(existing)
        return None

    p_date = purchase_date or date.today()
    if existing is None:
        kwargs: dict[str, Any] = {f"{kind}_id": equipment_id}
        existing = BudgetExpense(
            user_id=user_id,
            name=name,
            category=kind,
            price=_money(_d(price)),
            currency=currency or "EUR",
            quantity=1.0,
            unit="unit",
            purchase_date=p_date,
            vendor=vendor,
            amortization_shots=amortization_shots,
            **kwargs,
        )
        db.add(existing)
    else:
        existing.name = name
        existing.price = _money(_d(price))
        existing.currency = currency or "EUR"
        existing.purchase_date = p_date
        if vendor:
            existing.vendor = vendor
        if amortization_shots is not None:
            existing.amortization_shots = amortization_shots
        db.add(existing)
    return existing


def sync_all_catalog_to_budget(db: Session, user_id: str) -> dict[str, int]:
    """Idempotently import all coffee bags and equipment with prices into budget_expenses."""
    synced_bags = 0
    synced_equipment = 0

    coffees = list(
        db.scalars(
            select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.user_id == user_id)
        )
    )
    existing_bag_ids = set(
        db.scalars(
            select(BudgetExpense.coffee_bag_id).where(
                BudgetExpense.user_id == user_id,
                BudgetExpense.coffee_bag_id.is_not(None),
            )
        )
    )
    for coffee in coffees:
        for bag in coffee.bags:
            if bag.price and bag.price > 0 and bag.id not in existing_bag_ids:
                sync_bag_expense(db, user_id, coffee, bag)
                synced_bags += 1

    existing_machine_ids = set(
        db.scalars(
            select(BudgetExpense.machine_id).where(
                BudgetExpense.user_id == user_id, BudgetExpense.machine_id.is_not(None)
            )
        )
    )
    for m in db.scalars(select(Machine).where(Machine.user_id == user_id)):
        if m.purchase_price and m.purchase_price > 0 and m.id not in existing_machine_ids:
            sync_equipment_expense(
                db,
                user_id,
                kind="machine",
                equipment_id=m.id,
                name=m.display_label,
                price=m.purchase_price,
                currency=m.purchase_currency,
                purchase_date=m.purchase_date,
                vendor=m.brand,
                amortization_shots=m.amortization_shots,
            )
            synced_equipment += 1

    existing_grinder_ids = set(
        db.scalars(
            select(BudgetExpense.grinder_id).where(
                BudgetExpense.user_id == user_id, BudgetExpense.grinder_id.is_not(None)
            )
        )
    )
    for g in db.scalars(select(Grinder).where(Grinder.user_id == user_id)):
        if g.purchase_price and g.purchase_price > 0 and g.id not in existing_grinder_ids:
            sync_equipment_expense(
                db,
                user_id,
                kind="grinder",
                equipment_id=g.id,
                name=g.display_label,
                price=g.purchase_price,
                currency=g.purchase_currency,
                purchase_date=g.purchase_date,
                vendor=g.brand,
                amortization_shots=g.amortization_shots,
            )
            synced_equipment += 1

    existing_acc_ids = set(
        db.scalars(
            select(BudgetExpense.accessory_id).where(
                BudgetExpense.user_id == user_id, BudgetExpense.accessory_id.is_not(None)
            )
        )
    )
    for a in db.scalars(select(Accessory).where(Accessory.user_id == user_id)):
        if a.purchase_price and a.purchase_price > 0 and a.id not in existing_acc_ids:
            sync_equipment_expense(
                db,
                user_id,
                kind="accessory",
                equipment_id=a.id,
                name=a.name,
                price=a.purchase_price,
                currency=a.purchase_currency,
                purchase_date=a.purchase_date,
                vendor=a.brand,
                amortization_shots=a.amortization_shots,
            )
            synced_equipment += 1

    if synced_bags or synced_equipment:
        db.flush()
    return {"synced_bags": synced_bags, "synced_equipment": synced_equipment}


def record_budget_history(
    db: Session,
    user_id: str,
    *,
    monthly_budget: float | None = None,
    annual_budget: float | None = None,
    currency: str = "EUR",
) -> None:
    """Persist current month/year budget targets into budget_history."""
    today = date.today()
    entries: list[tuple[str, str, float]] = []
    if monthly_budget is not None:
        entries.append(("monthly", today.strftime("%Y-%m"), _money(_d(monthly_budget))))
    if annual_budget is not None:
        entries.append(("annual", today.strftime("%Y"), _money(_d(annual_budget))))

    for p_type, p_key, amount in entries:
        existing = db.scalar(
            select(BudgetHistory).where(
                BudgetHistory.user_id == user_id,
                BudgetHistory.period_type == p_type,
                BudgetHistory.period_key == p_key,
            )
        )
        if existing is None:
            db.add(
                BudgetHistory(
                    user_id=user_id,
                    period_type=p_type,
                    period_key=p_key,
                    budget_amount=amount,
                    currency=currency,
                )
            )
        else:
            existing.budget_amount = amount
            existing.currency = currency
            db.add(existing)


def _resolve_date_window(
    period: str,
    start_date: date | None,
    end_date: date | None,
) -> tuple[date | None, date | None]:
    today = date.today()
    if period == "week":
        return today - timedelta(days=6), today
    if period == "month":
        return today.replace(day=1), today
    if period == "quarter":
        return today - timedelta(days=89), today
    if period == "year":
        return today.replace(month=1, day=1), today
    if period == "custom":
        return start_date, end_date
    return None, None


def build_budget_summary(db: Session, user_id: str) -> dict[str, Any]:
    """Read only the amounts and brew fields used by Today, without loading the ledger."""
    settings = db.get(BudgetSettings, user_id)
    currency = settings.currency if settings else "EUR"
    target = settings.monthly_budget if settings else None
    prices = {**DEFAULT_CAFE_PRICES, **(settings.cafe_prices if settings else {})}
    today = date.today()
    start = today.replace(day=1)
    spend = sum((_d(price) for price in db.scalars(
        select(BudgetExpense.price).where(
            BudgetExpense.user_id == user_id, BudgetExpense.excluded.is_(False),
            BudgetExpense.currency == currency, BudgetExpense.purchase_date.between(start, today),
        )
    )), Decimal("0"))
    rows = db.execute(
        select(Extraction.extracted_at, Extraction.method, Extraction.drink_type, Extraction.dose_g,
               Extraction.direct_cost, Extraction.estimated_cost, Extraction.extra_ingredients_cost,
               Extraction.consumables_cost, CoffeeBag.price, CoffeeBag.initial_weight_g)
        .outerjoin(CoffeeBag, and_(CoffeeBag.id == Extraction.coffee_bag_id, CoffeeBag.user_id == user_id))
        .where(Extraction.user_id == user_id,
               func.coalesce(Extraction.estimated_cost_currency, CoffeeBag.currency, currency) == currency)
        .execution_options(yield_per=500)
    )
    savings = month_cost = Decimal("0")
    count = 0
    for row in rows:
        cost = row.direct_cost
        if cost is None:
            # Older journals may predate persisted per-drink costs.
            bean = row.estimated_cost
            if row.price is not None and row.initial_weight_g and row.dose_g:
                bean = _d(row.price) * _d(row.dose_g) / _d(row.initial_weight_g)
            if bean is None and row.extra_ingredients_cost is None and row.consumables_cost is None:
                continue
            cost = _money(_d(bean) + _d(row.extra_ingredients_cost) + _d(row.consumables_cost))
        drink = infer_drink_type(row.method, row.drink_type, row.dose_g)
        savings += _d(prices.get(drink, prices["espresso"])) - _d(cost)
        if start <= _ensure_utc(row.extracted_at).date() <= today:
            month_cost += _d(cost)
            count += 1
    return {
        "currency": currency, "month_spend": _money(spend), "monthly_budget": target,
        "monthly_remaining": _money(_d(target) - spend) if target and target > 0 else None,
        "avg_cup_cost": _money(month_cost / count) if count else None,
        "all_time_savings": _money(savings),
    }


def build_budget_dashboard(
    db: Session,
    user_id: str,
    *,
    period: str = "month",
    start_date: date | None = None,
    end_date: date | None = None,
    include_amortization: bool | None = None,
    locale: str = "fr",
) -> dict[str, Any]:
    """Build the comprehensive Coffee Budget financial dashboard from real persisted records."""
    is_fr = locale != "en"
    settings = db.get(BudgetSettings, user_id) or BudgetSettings(
        user_id=user_id, currency="EUR", include_amortization_default=False,
        default_machine_amortization_shots=1500, default_grinder_amortization_shots=2500,
    )
    use_amort = (
        settings.include_amortization_default
        if include_amortization is None
        else include_amortization
    )
    currency = settings.currency or "EUR"
    today = date.today()
    month_start = today.replace(day=1)
    year_start = today.replace(month=1, day=1)
    days_in_month = calendar.monthrange(today.year, today.month)[1]

    all_expenses = list(
        db.scalars(
            select(BudgetExpense)
            .where(BudgetExpense.user_id == user_id, BudgetExpense.excluded.is_(False))
            .order_by(BudgetExpense.purchase_date.desc(), BudgetExpense.created_at.desc())
        )
    )

    coffees = list(
        db.scalars(
            select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.user_id == user_id)
        )
    )
    coffee_by_id = {c.id: c for c in coffees}
    bag_by_id = {b.id: b for c in coffees for b in c.bags}

    machines = list(db.scalars(select(Machine).where(Machine.user_id == user_id)))
    grinders = list(db.scalars(select(Grinder).where(Grinder.user_id == user_id)))
    machine_by_id = {m.id: m for m in machines}
    grinder_by_id = {g.id: g for g in grinders}

    all_extractions = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting))
            .where(Extraction.user_id == user_id)
            .order_by(Extraction.extracted_at.asc())
        )
    )

    # No exchange rates are available. Never add amounts in different currencies.
    foreign = ({e.currency for e in all_expenses}
               | {b.currency for b in bag_by_id.values() if b.price}
               | {e.purchase_currency for e in [*machines, *grinders] if e.purchase_price}
               | {e.estimated_cost_currency for e in all_extractions}) - {currency, None}
    all_expenses = [e for e in all_expenses if e.currency == currency]
    machines = [m for m in machines if m.purchase_currency == currency]
    grinders = [g for g in grinders if g.purchase_currency == currency]
    logged_extractions = all_extractions
    all_extractions = [
        e for e in all_extractions
        if (e.estimated_cost_currency or getattr(bag_by_id.get(e.coffee_bag_id), "currency", currency)) == currency
    ]

    win_start, win_end = _resolve_date_window(period, start_date, end_date)

    def _in_window(d: date) -> bool:
        if win_start is not None and d < win_start:
            return False
        return not (win_end is not None and d > win_end)

    logged_period = [e for e in logged_extractions if _in_window(_ensure_utc(e.extracted_at).date())]
    period_expenses = [e for e in all_expenses if _in_window(e.purchase_date)]
    period_extractions = [
        ex for ex in all_extractions if _in_window(_ensure_utc(ex.extracted_at).date())
    ]

    # Spend KPIs (Decimal exact)
    month_spend_dec = sum(
        (_d(e.price) for e in all_expenses if e.purchase_date >= month_start and e.purchase_date <= today),
        Decimal("0"),
    )
    year_spend_dec = sum(
        (_d(e.price) for e in all_expenses if e.purchase_date >= year_start and e.purchase_date <= today),
        Decimal("0"),
    )
    total_spend_dec = sum((_d(e.price) for e in all_expenses), Decimal("0"))
    period_spend_dec = sum((_d(e.price) for e in period_expenses), Decimal("0"))

    # End-of-month projection (linear run-rate on current month's non-capital or total spend)
    # Use recurring spend (non machine/grinder) + actual capital spend already made this month for realistic forecast!
    month_recurring_dec = sum(
        (
            _d(e.price)
            for e in all_expenses
            if e.purchase_date >= month_start
            and e.purchase_date <= today
            and e.category not in ("machine", "grinder")
        ),
        Decimal("0"),
    )
    month_capital_dec = month_spend_dec - month_recurring_dec
    if today.day > 0:
        projected_eom_dec = (
            (month_recurring_dec / _d(today.day)) * _d(days_in_month) + month_capital_dec
        )
    else:
        projected_eom_dec = month_spend_dec

    # Budget progress & alerts
    monthly_remaining: float | None = None
    monthly_pct: float | None = None
    monthly_alert: str | None = None
    if settings.monthly_budget is not None and settings.monthly_budget > 0:
        mb_dec = _d(settings.monthly_budget)
        monthly_remaining = _money(mb_dec - month_spend_dec)
        monthly_pct = round(float((month_spend_dec / mb_dec) * Decimal("100")), 1)
        if month_spend_dec > mb_dec:
            monthly_alert = "exceeded"
        elif monthly_pct >= 85.0:
            monthly_alert = "warning"
        elif projected_eom_dec > mb_dec:
            monthly_alert = "projected_exceeded"

    annual_remaining: float | None = None
    annual_pct: float | None = None
    annual_alert: str | None = None
    if settings.annual_budget is not None and settings.annual_budget > 0:
        ab_dec = _d(settings.annual_budget)
        annual_remaining = _money(ab_dec - year_spend_dec)
        annual_pct = round(float((year_spend_dec / ab_dec) * Decimal("100")), 1)
        if year_spend_dec > ab_dec:
            annual_alert = "exceeded"
        elif annual_pct >= 85.0:
            annual_alert = "warning"

    # Per-cup cost analysis (direct vs full with amortization)
    direct_costs: list[Decimal] = []
    full_costs: list[Decimal] = []
    cafe_prices_map: dict[str, float] = {**DEFAULT_CAFE_PRICES, **(settings.cafe_prices or {})}

    cafe_equiv_period_dec = Decimal("0")
    home_direct_period_dec = Decimal("0")
    home_full_period_dec = Decimal("0")
    comparable_cups_period = 0

    # For value-for-money by coffee & by origin (all-time or period)
    coffee_vfm: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"name": "", "roaster": None, "origin": None, "costs": [], "ratings": [], "cups": 0}
    )
    origin_vfm: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"origin": "", "costs": [], "ratings": [], "cups": 0}
    )

    for ex in period_extractions:
        bag = bag_by_id.get(ex.coffee_bag_id) if ex.coffee_bag_id else None
        machine = machine_by_id.get(ex.machine_id) if ex.machine_id else None
        grinder = grinder_by_id.get(ex.grinder_id) if ex.grinder_id else None

        # Compute fresh if not stored, or honor stored values
        bean_c, direct_c, full_c, _cur = compute_extraction_costs(
            dose_g=ex.dose_g,
            bag=bag,
            machine=machine,
            grinder=grinder,
            extra_ingredients_cost=ex.extra_ingredients_cost,
            consumables_cost=ex.consumables_cost,
            settings=settings,
        )
        eff_direct = ex.direct_cost if ex.direct_cost is not None else (direct_c if direct_c is not None else ex.estimated_cost)
        eff_full = ex.full_cost if ex.full_cost is not None else (full_c if full_c is not None else eff_direct)

        if eff_direct is not None:
            d_dec = _d(eff_direct)
            direct_costs.append(d_dec)
            home_direct_period_dec += d_dec

        if eff_full is not None:
            f_dec = _d(eff_full)
            full_costs.append(f_dec)
            home_full_period_dec += f_dec

        # Cafe comparison for every cup in period
        drink = infer_drink_type(ex.method, ex.drink_type, ex.dose_g)
        cafe_price = cafe_prices_map.get(drink, cafe_prices_map.get("espresso", 2.50))
        if eff_direct is not None:
            cafe_equiv_period_dec += _d(cafe_price)
            comparable_cups_period += 1

        # Value-for-money aggregation
        c_obj = coffee_by_id.get(ex.coffee_id) if ex.coffee_id else None
        c_key = ex.coffee_id or (ex.coffee_name_snapshot or "")
        if c_key:
            entry = coffee_vfm[c_key]
            entry["name"] = c_obj.name if c_obj else (ex.coffee_name_snapshot or c_key)
            entry["roaster"] = c_obj.roaster if c_obj else None
            entry["origin"] = c_obj.origin_country if c_obj else None
            entry["cups"] += 1
            if eff_direct is not None:
                entry["costs"].append(_d(eff_direct))
            if ex.tasting and ex.tasting.overall_rating is not None:
                entry["ratings"].append(float(ex.tasting.overall_rating))

        if c_obj and c_obj.origin_country:
            orig_label = c_obj.origin_country.strip()
            o_entry = origin_vfm[orig_label]
            o_entry["origin"] = orig_label
            o_entry["cups"] += 1
            if eff_direct is not None:
                o_entry["costs"].append(_d(eff_direct))
            if ex.tasting and ex.tasting.overall_rating is not None:
                o_entry["ratings"].append(float(ex.tasting.overall_rating))

    # All-time coffee shop savings for savings goal & equipment ROI
    all_cafe_equiv_dec = Decimal("0")
    all_home_direct_dec = Decimal("0")
    all_comparable_cups = 0
    for ex in all_extractions:
        bag = bag_by_id.get(ex.coffee_bag_id) if ex.coffee_bag_id else None
        machine = machine_by_id.get(ex.machine_id) if ex.machine_id else None
        grinder = grinder_by_id.get(ex.grinder_id) if ex.grinder_id else None
        _, direct_c, _, _ = compute_extraction_costs(
            dose_g=ex.dose_g,
            bag=bag,
            machine=machine,
            grinder=grinder,
            extra_ingredients_cost=ex.extra_ingredients_cost,
            consumables_cost=ex.consumables_cost,
            settings=settings,
        )
        eff_direct = ex.direct_cost if ex.direct_cost is not None else (direct_c if direct_c is not None else ex.estimated_cost)
        if eff_direct is not None:
            drink = infer_drink_type(ex.method, ex.drink_type, ex.dose_g)
            cafe_price = cafe_prices_map.get(drink, cafe_prices_map.get("espresso", 2.50))
            all_cafe_equiv_dec += _d(cafe_price)
            all_home_direct_dec += _d(eff_direct)
            all_comparable_cups += 1

    avg_direct_cost = (
        _money(sum(direct_costs, Decimal("0")) / _d(len(direct_costs))) if direct_costs else None
    )
    avg_full_cost = (
        _money(sum(full_costs, Decimal("0")) / _d(len(full_costs))) if full_costs else None
    )
    avg_cup_cost = avg_full_cost if use_amort else avg_direct_cost

    # Savings
    period_savings_direct = (
        _money(cafe_equiv_period_dec - home_direct_period_dec) if comparable_cups_period > 0 else 0.0
    )
    period_savings_full = (
        _money(cafe_equiv_period_dec - home_full_period_dec) if comparable_cups_period > 0 else 0.0
    )
    all_time_savings = (
        _money(all_cafe_equiv_dec - all_home_direct_dec) if all_comparable_cups > 0 else 0.0
    )

    # Average net saving per cup for equipment ROI break-even
    avg_saving_per_cup_dec: Decimal | None = None
    if all_comparable_cups > 0 and all_cafe_equiv_dec > all_home_direct_dec:
        avg_saving_per_cup_dec = (all_cafe_equiv_dec - all_home_direct_dec) / _d(all_comparable_cups)
    else:
        # Transparent fallback benchmark when no priced cups exist yet: espresso cafe price minus 0.85 EUR estimate
        # Wait: respect BaristApp honesty rule! Only compute ROI using actual average saving if available,
        # else clearly flag assumption using default espresso reference price - 0.85 estimate if user has equipment!
        ref_espresso = _d(cafe_prices_map.get("double_espresso", cafe_prices_map.get("espresso", 3.50)))
        if ref_espresso > Decimal("0.90"):
            avg_saving_per_cup_dec = ref_espresso - Decimal("0.90")

    # Equipment ROI items (machines, grinders, and capital equipment expenses)
    equipment_roi: list[dict[str, Any]] = []
    seen_eq_expense_ids: set[str] = set()

    def _append_roi_item(
        *,
        item_id: str,
        name: str,
        category: str,
        price: float,
        cups_logged: int,
    ) -> None:
        price_dec = _d(price)
        if price_dec <= 0:
            return
        cups_to_breakeven: int | None = None
        progress_pct = 0.0
        cost_per_cup_actual: float | None = None
        if cups_logged > 0:
            cost_per_cup_actual = _money(price_dec / _d(cups_logged))
        if avg_saving_per_cup_dec and avg_saving_per_cup_dec > 0:
            cups_to_breakeven = int((price_dec / avg_saving_per_cup_dec).to_integral_value(rounding=ROUND_HALF_UP))
            if cups_to_breakeven > 0:
                progress_pct = min(100.0, round((cups_logged / cups_to_breakeven) * 100.0, 1))
        equipment_roi.append(
            {
                "id": item_id,
                "name": name,
                "category": category,
                "purchase_price": _money(price_dec),
                "cups_logged": cups_logged,
                "cups_to_breakeven": cups_to_breakeven,
                "cups_remaining": max(0, (cups_to_breakeven or 0) - cups_logged)
                if cups_to_breakeven is not None
                else None,
                "amortized": cups_to_breakeven is not None and cups_logged >= cups_to_breakeven,
                "progress_pct": progress_pct,
                "actual_cost_per_cup": cost_per_cup_actual,
            }
        )

    for m in machines:
        if m.purchase_price and m.purchase_price > 0:
            cups = sum(1 for ex in logged_extractions if ex.machine_id == m.id)
            _append_roi_item(
                item_id=m.id, name=m.display_label, category="machine", price=m.purchase_price, cups_logged=cups
            )
            seen_eq_expense_ids.add(f"machine:{m.id}")

    for g in grinders:
        if g.purchase_price and g.purchase_price > 0:
            cups = sum(1 for ex in logged_extractions if ex.grinder_id == g.id)
            _append_roi_item(
                item_id=g.id, name=g.display_label, category="grinder", price=g.purchase_price, cups_logged=cups
            )
            seen_eq_expense_ids.add(f"grinder:{g.id}")

    # Also include standalone machine/grinder expenses added directly in Budget
    for exp in all_expenses:
        if exp.category in ("machine", "grinder") and exp.price > 0:
            key = (
                f"machine:{exp.machine_id}"
                if exp.machine_id
                else f"grinder:{exp.grinder_id}"
                if exp.grinder_id
                else f"exp:{exp.id}"
            )
            if key in seen_eq_expense_ids:
                continue
            seen_eq_expense_ids.add(key)
            _append_roi_item(
                item_id=exp.id,
                name=exp.name,
                category=exp.category,
                price=exp.price,
                cups_logged=len(logged_extractions),
            )

    # Category breakdown & monthly evolution series
    by_category_dec: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    by_month_dec: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for exp in period_expenses:
        by_category_dec[exp.category] += _d(exp.price)
        by_month_dec[exp.purchase_date.strftime("%Y-%m")] += _d(exp.price)

    category_breakdown = [
        {
            "category": cat,
            "amount": _money(amt),
            "share_pct": round(float((amt / period_spend_dec) * Decimal("100")), 1)
            if period_spend_dec > 0
            else 0.0,
        }
        for cat, amt in sorted(by_category_dec.items(), key=lambda x: -x[1])
    ]

    spend_series = [
        {"month": mk, "amount": _money(amt)} for mk, amt in sorted(by_month_dec.items())
    ]

    # Best value-for-money coffees (rating / cost per cup)
    best_value_coffees = []
    for _k, item in coffee_vfm.items():
        if item["costs"] and item["ratings"]:
            avg_c = _money(sum(item["costs"], Decimal("0")) / _d(len(item["costs"])))
            avg_r = round(sum(item["ratings"]) / len(item["ratings"]), 2)
            vfm_score = round(avg_r / avg_c, 2) if avg_c > 0 else None
            best_value_coffees.append(
                {
                    "name": item["name"],
                    "roaster": item["roaster"],
                    "origin": item["origin"],
                    "avg_rating": avg_r,
                    "avg_cup_cost": avg_c,
                    "value_score": vfm_score,
                    "cups": item["cups"],
                }
            )
    best_value_coffees.sort(key=lambda x: (-(x["value_score"] or 0), -x["avg_rating"]))

    best_value_origins = []
    for _k, item in origin_vfm.items():
        if item["costs"] and item["ratings"]:
            avg_c = _money(sum(item["costs"], Decimal("0")) / _d(len(item["costs"])))
            avg_r = round(sum(item["ratings"]) / len(item["ratings"]), 2)
            vfm_score = round(avg_r / avg_c, 2) if avg_c > 0 else None
            best_value_origins.append(
                {
                    "origin": item["origin"],
                    "avg_rating": avg_r,
                    "avg_cup_cost": avg_c,
                    "value_score": vfm_score,
                    "cups": item["cups"],
                }
            )
    best_value_origins.sort(key=lambda x: (-(x["value_score"] or 0), -x["avg_rating"]))

    # Per-coffee pricing ledger (all coffees with at least one priced bag, even before ratings exist)
    all_coffee_ext_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"costs": [], "ratings": [], "cups": 0}
    )
    for ex in all_extractions:
        if not ex.coffee_id:
            continue
        st = all_coffee_ext_stats[ex.coffee_id]
        st["cups"] += 1
        bag = bag_by_id.get(ex.coffee_bag_id) if ex.coffee_bag_id else None
        machine = machine_by_id.get(ex.machine_id) if ex.machine_id else None
        grinder = grinder_by_id.get(ex.grinder_id) if ex.grinder_id else None
        _, direct_c, _, _ = compute_extraction_costs(
            dose_g=ex.dose_g,
            bag=bag,
            machine=machine,
            grinder=grinder,
            extra_ingredients_cost=ex.extra_ingredients_cost,
            consumables_cost=ex.consumables_cost,
            settings=settings,
        )
        eff_direct = (
            ex.direct_cost
            if ex.direct_cost is not None
            else (direct_c if direct_c is not None else ex.estimated_cost)
        )
        if eff_direct is not None:
            st["costs"].append(_d(eff_direct))
        if ex.tasting and ex.tasting.overall_rating is not None:
            st["ratings"].append(float(ex.tasting.overall_rating))

    coffee_prices: list[dict[str, Any]] = []
    status_rank = {"active": 0, "in_stock": 1, "finished": 2, "wishlist": 3}
    for c in coffees:
        priced_bags = [b for b in c.bags if b.price is not None and b.price >= 0 and b.currency == currency]
        if not priced_bags:
            continue
        # Prefer active priced bag, then unopened, then newest priced bag
        bag_rank = {"active": 0, "unopened": 1, "finished": 2}
        sorted_bags = sorted(
            priced_bags,
            key=lambda b: (
                bag_rank.get(b.status, 3),
                -(b.created_at.timestamp() if b.created_at else 0.0),
            ),
        )
        ref_bag = sorted_bags[0]
        total_spent_dec = sum((_d(b.price) for b in priced_bags), Decimal("0"))
        price_per_kg: float | None = None
        est_cup_18g: float | None = None
        if ref_bag.price is not None and ref_bag.initial_weight_g and ref_bag.initial_weight_g > 0:
            price_per_kg = _money((_d(ref_bag.price) / _d(ref_bag.initial_weight_g)) * Decimal("1000"))
            est_cup_18g = _money((_d(ref_bag.price) / _d(ref_bag.initial_weight_g)) * Decimal("18"))

        ext_st = all_coffee_ext_stats.get(c.id)
        real_avg_cup = (
            _money(sum(ext_st["costs"], Decimal("0")) / _d(len(ext_st["costs"])))
            if ext_st and ext_st["costs"]
            else None
        )
        avg_rating_val = (
            round(sum(ext_st["ratings"]) / len(ext_st["ratings"]), 1)
            if ext_st and ext_st["ratings"]
            else c.personal_rating
        )
        coffee_prices.append(
            {
                "coffee_id": c.id,
                "name": c.name,
                "roaster": c.roaster,
                "origin": c.origin_country,
                "status": c.status,
                "latest_bag_price": _money(_d(ref_bag.price)),
                "latest_bag_weight_g": ref_bag.initial_weight_g,
                "currency": ref_bag.currency or currency,
                "price_per_kg": price_per_kg,
                "avg_cup_cost": real_avg_cup,
                "est_cup_cost_18g": est_cup_18g,
                "total_spent": _money(total_spent_dec),
                "bags_count": len(priced_bags),
                "cups": ext_st["cups"] if ext_st else 0,
                "avg_rating": avg_rating_val,
            }
        )
    coffee_prices.sort(
        key=lambda item: (
            status_rank.get(item["status"], 9),
            item["price_per_kg"] if item["price_per_kg"] is not None else 999999.0,
            item["name"].lower(),
        )
    )

    total_grams = round(
        sum(ex.dose_g for ex in logged_period if ex.dose_g and ex.dose_g > 0), 1
    )

    assumptions = (
        [
            f"Prix de référence coffee shop personnalisables (ex. espresso {cafe_prices_map.get('espresso', 2.5):.2f} {currency}, cappuccino {cafe_prices_map.get('cappuccino', 4.2):.2f} {currency}).",
            "Le coût direct inclut uniquement les grains pesés (dose ÷ poids initial × prix du paquet) + ingrédients et consommables déclarés.",
            f"Le coût complet ajoute l'amortissement facultatif du matériel (par défaut {settings.default_machine_amortization_shots} tasses/machine, {settings.default_grinder_amortization_shots} tasses/moulin).",
            (
                f"Rentabilisation du matériel calculée sur votre économie réelle moyenne de {_money(avg_saving_per_cup_dec)} {currency}/tasse ({all_comparable_cups} tasses chiffrées)."
                if all_comparable_cups > 0 and avg_saving_per_cup_dec
                else "Aucune tasse chiffrée encore enregistrée : l'estimation de rentabilisation utilise un repère indicatif basé sur le prix coffee shop renseigné."
            ),
            "Électricité, eau du réseau et entretien ponctuel ne sont inclus que si vous les enregistrez comme dépenses ou consommables.",
        ]
        if is_fr
        else [
            f"Customizable coffee shop benchmark prices (e.g. espresso {cafe_prices_map.get('espresso', 2.5):.2f} {currency}, cappuccino {cafe_prices_map.get('cappuccino', 4.2):.2f} {currency}).",
            "Direct cup cost includes only weighed beans (dose ÷ bag initial weight × bag price) plus logged milk/ingredients and consumables.",
            f"Full cup cost adds optional equipment amortization (defaults: {settings.default_machine_amortization_shots} cups/machine, {settings.default_grinder_amortization_shots} cups/grinder).",
            (
                f"Equipment break-even uses your real average saving of {_money(avg_saving_per_cup_dec)} {currency}/cup across {all_comparable_cups} costed cups."
                if all_comparable_cups > 0 and avg_saving_per_cup_dec
                else "No costed cups logged yet: break-even uses an indicative estimate derived from your configured coffee shop prices."
            ),
            "Electricity, tap water, and maintenance are only included when logged as expenses or consumables.",
        ]
    )

    if foreign:
        assumptions.insert(0, ("Devises exclues des totaux" if is_fr else "Currencies excluded from totals") + " (" + ", ".join(sorted(foreign)) + ")")

    savings_goal_pct: float | None = None
    if settings.savings_goal and settings.savings_goal > 0:
        savings_goal_pct = min(
            100.0, max(0.0, round((all_time_savings / settings.savings_goal) * 100.0, 1))
        )

    history_rows = list(
        db.scalars(
            select(BudgetHistory)
            .where(BudgetHistory.user_id == user_id)
            .order_by(BudgetHistory.period_key.desc())
            .limit(24)
        )
    )

    return {
        "currency": currency,
        "excluded_currencies": sorted(foreign),
        "period": period,
        "start_date": win_start.isoformat() if win_start else None,
        "end_date": win_end.isoformat() if win_end else None,
        "include_amortization": use_amort,
        "kpis": {
            "month_spend": _money(month_spend_dec),
            "year_spend": _money(year_spend_dec),
            "total_spend": _money(total_spend_dec),
            "period_spend": _money(period_spend_dec),
            "avg_cup_cost": avg_cup_cost,
            "avg_direct_cup_cost": avg_direct_cost,
            "avg_full_cup_cost": avg_full_cost,
            "cups_prepared": len(logged_period),
            "total_cups_all_time": len(logged_extractions),
            "grams_consumed": total_grams,
            "monthly_budget": settings.monthly_budget,
            "monthly_remaining": monthly_remaining,
            "monthly_pct": monthly_pct,
            "monthly_alert": monthly_alert,
            "projected_month_end_spend": _money(projected_eom_dec),
            "annual_budget": settings.annual_budget,
            "annual_remaining": annual_remaining,
            "annual_pct": annual_pct,
            "annual_alert": annual_alert,
        },
        "cafe_comparison": {
            "comparable_cups_period": comparable_cups_period,
            "cafe_equivalent_period": _money(cafe_equiv_period_dec),
            "home_direct_period": _money(home_direct_period_dec),
            "home_full_period": _money(home_full_period_dec),
            "savings_direct_period": period_savings_direct,
            "savings_full_period": period_savings_full,
            "all_time_savings": all_time_savings,
            "avg_saving_per_cup": _money(avg_saving_per_cup_dec) if avg_saving_per_cup_dec else None,
            "cafe_prices": cafe_prices_map,
            "savings_goal": settings.savings_goal,
            "savings_goal_label": settings.savings_goal_label,
            "savings_goal_pct": savings_goal_pct,
            "assumptions": assumptions,
        },
        "equipment_roi": equipment_roi,
        "category_breakdown": category_breakdown,
        "spend_series": spend_series,
        "coffee_prices": coffee_prices,
        "best_value_coffees": best_value_coffees[:8],
        "best_value_origins": best_value_origins[:8],
        "budget_history": [
            {
                "id": h.id,
                "period_type": h.period_type,
                "period_key": h.period_key,
                "budget_amount": h.budget_amount,
                "currency": h.currency,
                "created_at": h.created_at.isoformat(),
            }
            for h in history_rows
        ],
    }
