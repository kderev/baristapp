"""Coffee Budget REST endpoints: expenses CRUD, catalog sync, settings, dashboard, and CSV export."""

from __future__ import annotations

import csv
import io
from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.budget import BudgetExpense, BudgetHistory
from app.models.coffee import CoffeeBag
from app.models.equipment import Accessory, Grinder, Machine
from app.models.upload import UploadedFile
from app.models.user import User, UserProfile
from app.schemas.budget import (
    BudgetExpenseCreate,
    BudgetExpenseResponse,
    BudgetExpenseUpdate,
    BudgetHistoryItem,
    BudgetSettingsResponse,
    BudgetSettingsUpdate,
)
from app.services.budget import (
    build_budget_dashboard,
    get_or_create_budget_settings,
    record_budget_history,
    sync_all_catalog_to_budget,
)

router = APIRouter(prefix="/budget", tags=["budget"])

_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _csv_safe(value: Any) -> Any:
    if isinstance(value, str) and value and value[0] in _CSV_FORMULA_PREFIXES:
        return f"'{value}"
    return value


def _verify_expense_refs(
    db: Session,
    user_id: str,
    *,
    receipt_photo_id: str | None = None,
    coffee_bag_id: str | None = None,
    machine_id: str | None = None,
    grinder_id: str | None = None,
    accessory_id: str | None = None,
) -> None:
    if receipt_photo_id:
        ok = db.scalar(
            select(UploadedFile.id).where(
                UploadedFile.id == receipt_photo_id, UploadedFile.user_id == user_id
            )
        )
        if not ok:
            raise HTTPException(status_code=404, detail="Receipt photo not found.")
    if coffee_bag_id:
        ok = db.scalar(
            select(CoffeeBag.id).where(CoffeeBag.id == coffee_bag_id, CoffeeBag.user_id == user_id)
        )
        if not ok:
            raise HTTPException(status_code=404, detail="Coffee bag not found.")
    if machine_id:
        ok = db.scalar(
            select(Machine.id).where(Machine.id == machine_id, Machine.user_id == user_id)
        )
        if not ok:
            raise HTTPException(status_code=404, detail="Machine not found.")
    if grinder_id:
        ok = db.scalar(
            select(Grinder.id).where(Grinder.id == grinder_id, Grinder.user_id == user_id)
        )
        if not ok:
            raise HTTPException(status_code=404, detail="Grinder not found.")
    if accessory_id:
        ok = db.scalar(
            select(Accessory.id).where(Accessory.id == accessory_id, Accessory.user_id == user_id)
        )
        if not ok:
            raise HTTPException(status_code=404, detail="Accessory not found.")


@router.get("/dashboard")
def get_budget_dashboard(
    period: str = Query(default="month", pattern="^(week|month|quarter|year|all|custom)$"),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    include_amortization: bool | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    result = build_budget_dashboard(
        db,
        user.id,
        period=period,
        start_date=start_date,
        end_date=end_date,
        include_amortization=include_amortization,
        locale=locale,
    )
    return result


@router.get("/expenses", response_model=list[BudgetExpenseResponse])
def list_expenses(
    category: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=200, ge=1, le=500),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BudgetExpenseResponse]:
    stmt = select(BudgetExpense).where(BudgetExpense.user_id == user.id, BudgetExpense.excluded.is_(False))
    if category:
        stmt = stmt.where(BudgetExpense.category == category)
    if start_date:
        stmt = stmt.where(BudgetExpense.purchase_date >= start_date)
    if end_date:
        stmt = stmt.where(BudgetExpense.purchase_date <= end_date)
    if search and search.strip():
        pat = f"%{search.strip()}%"
        stmt = stmt.where(
            BudgetExpense.name.ilike(pat)
            | BudgetExpense.vendor.ilike(pat)
            | BudgetExpense.notes.ilike(pat)
        )
    stmt = stmt.order_by(BudgetExpense.purchase_date.desc(), BudgetExpense.created_at.desc()).limit(
        limit
    )
    return [BudgetExpenseResponse.model_validate(r) for r in db.scalars(stmt)]


@router.post("/expenses", response_model=BudgetExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(
    payload: BudgetExpenseCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetExpenseResponse:
    _verify_expense_refs(
        db,
        user.id,
        receipt_photo_id=payload.receipt_photo_id,
        coffee_bag_id=payload.coffee_bag_id,
        machine_id=payload.machine_id,
        grinder_id=payload.grinder_id,
        accessory_id=payload.accessory_id,
    )
    expense = BudgetExpense(user_id=user.id, **payload.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return BudgetExpenseResponse.model_validate(expense)


@router.patch("/expenses/{expense_id}", response_model=BudgetExpenseResponse)
def update_expense(
    expense_id: str,
    payload: BudgetExpenseUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetExpenseResponse:
    expense = db.scalar(
        select(BudgetExpense).where(
            BudgetExpense.id == expense_id, BudgetExpense.user_id == user.id, BudgetExpense.excluded.is_(False)
        )
    )
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "receipt_photo_id" in updates:
        _verify_expense_refs(db, user.id, receipt_photo_id=updates["receipt_photo_id"])
    for k, v in updates.items():
        setattr(expense, k, v)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return BudgetExpenseResponse.model_validate(expense)


@router.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    expense = db.scalar(
        select(BudgetExpense).where(
            BudgetExpense.id == expense_id, BudgetExpense.user_id == user.id, BudgetExpense.excluded.is_(False)
        )
    )
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    if any((expense.coffee_bag_id, expense.machine_id, expense.grinder_id, expense.accessory_id)):
        expense.excluded = True
        expense.receipt_photo_id = None
    else:
        db.delete(expense)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/sync-catalog")
def sync_catalog_expenses(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    res = sync_all_catalog_to_budget(db, user.id)
    db.commit()
    return res


@router.get("/settings", response_model=BudgetSettingsResponse)
def get_budget_settings(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetSettingsResponse:
    settings = get_or_create_budget_settings(db, user.id)
    db.commit()
    return BudgetSettingsResponse.model_validate(settings)


@router.patch("/settings", response_model=BudgetSettingsResponse)
def update_budget_settings(
    payload: BudgetSettingsUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetSettingsResponse:
    settings = get_or_create_budget_settings(db, user.id)
    updates = payload.model_dump(exclude_unset=True)

    if "cafe_prices" in updates and updates["cafe_prices"] is not None:
        cleaned: dict[str, float] = {}
        for k, v in updates["cafe_prices"].items():
            key = str(k).strip().lower()[:48]
            if not key:
                continue
            if v < 0 or v > 500:
                raise HTTPException(status_code=400, detail="Cafe price out of valid range.")
            cleaned[key] = round(float(v), 2)
        updates["cafe_prices"] = cleaned

    for k, v in updates.items():
        setattr(settings, k, v)
    db.add(settings)

    if "monthly_budget" in updates or "annual_budget" in updates:
        record_budget_history(
            db,
            user.id,
            monthly_budget=settings.monthly_budget if "monthly_budget" in updates else None,
            annual_budget=settings.annual_budget if "annual_budget" in updates else None,
            currency=settings.currency,
        )

    db.commit()
    db.refresh(settings)
    return BudgetSettingsResponse.model_validate(settings)


@router.get("/history", response_model=list[BudgetHistoryItem])
def list_budget_history(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BudgetHistoryItem]:
    rows = list(
        db.scalars(
            select(BudgetHistory)
            .where(BudgetHistory.user_id == user.id)
            .order_by(BudgetHistory.period_key.desc())
            .limit(48)
        )
    )
    return [BudgetHistoryItem.model_validate(r) for r in rows]


@router.get("/export/expenses.csv")
def export_expenses_csv(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    rows = list(
        db.scalars(
            select(BudgetExpense)
            .where(BudgetExpense.user_id == user.id, BudgetExpense.excluded.is_(False))
            .order_by(BudgetExpense.purchase_date.desc())
        )
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "id",
            "purchase_date",
            "name",
            "category",
            "price",
            "currency",
            "quantity",
            "unit",
            "vendor",
            "notes",
        ]
    )
    for r in rows:
        writer.writerow(
            [
                _csv_safe(v)
                for v in (
                    r.id,
                    r.purchase_date.isoformat(),
                    r.name,
                    r.category,
                    f"{r.price:.2f}",
                    r.currency,
                    r.quantity,
                    r.unit or "",
                    r.vendor or "",
                    r.notes or "",
                )
            ]
        )
    return Response(
        content=buf.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="baristapp-budget-expenses.csv"'},
    )


@router.get("/export/summary.csv")
def export_budget_summary_csv(
    period: str = Query(default="year", pattern="^(week|month|quarter|year|all|custom)$"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    data = build_budget_dashboard(db, user.id, period=period, locale="fr")
    kpis = data["kpis"]
    cafe = data["cafe_comparison"]

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric", "value", "currency_or_unit"])
    rows = [
        ("period", period, ""),
        ("month_spend", kpis["month_spend"], data["currency"]),
        ("year_spend", kpis["year_spend"], data["currency"]),
        ("total_spend", kpis["total_spend"], data["currency"]),
        ("period_spend", kpis["period_spend"], data["currency"]),
        ("avg_direct_cup_cost", kpis["avg_direct_cup_cost"] if kpis["avg_direct_cup_cost"] is not None else "", data["currency"]),
        ("avg_full_cup_cost", kpis["avg_full_cup_cost"] if kpis["avg_full_cup_cost"] is not None else "", data["currency"]),
        ("cups_prepared", kpis["cups_prepared"], "cups"),
        ("grams_consumed", kpis["grams_consumed"], "g"),
        ("cafe_equivalent_period", cafe["cafe_equivalent_period"], data["currency"]),
        ("savings_direct_period", cafe["savings_direct_period"], data["currency"]),
        ("all_time_savings", cafe["all_time_savings"], data["currency"]),
    ]
    for m, v, u in rows:
        writer.writerow([_csv_safe(m), _csv_safe(v), _csv_safe(u)])

    return Response(
        content=buf.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="baristapp-budget-summary.csv"'},
    )
