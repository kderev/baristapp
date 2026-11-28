"""Statistics, Taste Profile, and Annual Wrapped API endpoints."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services.stats import (
    compute_annual_wrapped,
    compute_stats_overview,
    compute_taste_profile,
)

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/overview")
def get_stats_overview(
    period: str = Query(default="all", pattern="^(7d|30d|90d|365d|all)$"),
    coffee_id: str | None = Query(default=None),
    roaster: str | None = Query(default=None),
    machine_id: str | None = Query(default=None),
    grinder_id: str | None = Query(default=None),
    method: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return compute_stats_overview(
        db,
        user.id,
        period=period,
        coffee_id=coffee_id,
        roaster=roaster,
        machine_id=machine_id,
        grinder_id=grinder_id,
        method=method,
    )


@router.get("/taste-profile")
def get_taste_profile(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return compute_taste_profile(db, user.id)


@router.get("/wrapped")
def get_annual_wrapped(
    year: int = Query(default_factory=lambda: datetime.now(UTC).year, ge=2020, le=2100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return compute_annual_wrapped(db, user.id, year)
