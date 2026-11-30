"""Statistics, Taste Profile preference learning, and Annual Wrapped services.

All numbers are strictly computed from real persisted user records — zero fabricated metrics.
Every taste preference explicitly includes its sample size (n) and flags insufficient data.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from statistics import mean, pstdev
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.coffee import Coffee, CoffeeBag
from app.models.extraction import Extraction, TastingEvaluation
from app.models.user import UserProfile


def _ensure_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


def _period_cutoff(period: str) -> datetime | None:
    now = datetime.now(UTC)
    if period == "7d":
        return now - timedelta(days=7)
    if period == "30d":
        return now - timedelta(days=30)
    if period == "90d":
        return now - timedelta(days=90)
    if period == "365d":
        return now - timedelta(days=365)
    return None


def compute_stats_overview(
    db: Session,
    user_id: str,
    *,
    period: str = "all",
    coffee_id: str | None = None,
    roaster: str | None = None,
    machine_id: str | None = None,
    grinder_id: str | None = None,
    method: str | None = None,
) -> dict[str, Any]:
    cutoff = _period_cutoff(period)

    coffees = list(
        db.scalars(
            select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.user_id == user_id)
        )
    )
    coffee_by_id = {c.id: c for c in coffees}

    stmt = (
        select(Extraction)
        .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
        .where(Extraction.user_id == user_id)
        .order_by(Extraction.extracted_at.asc())
    )
    if cutoff is not None:
        stmt = stmt.where(Extraction.extracted_at >= cutoff)
    if coffee_id:
        stmt = stmt.where(Extraction.coffee_id == coffee_id)
    if machine_id:
        stmt = stmt.where(Extraction.machine_id == machine_id)
    if grinder_id:
        stmt = stmt.where(Extraction.grinder_id == grinder_id)
    if method:
        stmt = stmt.where(Extraction.method == method)

    extractions = list(db.scalars(stmt))
    if roaster:
        r_low = roaster.strip().lower()
        extractions = [
            e
            for e in extractions
            if e.coffee_id
            and e.coffee_id in coffee_by_id
            and (coffee_by_id[e.coffee_id].roaster or "").lower() == r_low
        ]

    # Bags for spend calculations
    bags = list(db.scalars(select(CoffeeBag).where(CoffeeBag.user_id == user_id)))
    now = datetime.now(UTC)
    month_prefix = now.strftime("%Y-%m")
    year_prefix = now.strftime("%Y")

    monthly_spend = round(
        sum(
            b.price
            for b in bags
            if b.price is not None
            and (
                (b.purchase_date and b.purchase_date.strftime("%Y-%m") == month_prefix)
                or (
                    b.purchase_date is None
                    and _ensure_utc(b.created_at).strftime("%Y-%m") == month_prefix
                )
            )
        ),
        2,
    )
    yearly_spend = round(
        sum(
            b.price
            for b in bags
            if b.price is not None
            and (
                (b.purchase_date and b.purchase_date.strftime("%Y") == year_prefix)
                or (
                    b.purchase_date is None
                    and _ensure_utc(b.created_at).strftime("%Y") == year_prefix
                )
            )
        ),
        2,
    )

    ratings = [
        e.tasting.overall_rating
        for e in extractions
        if e.tasting and e.tasting.overall_rating is not None
    ]
    ratios = [e.brew_ratio for e in extractions if e.brew_ratio is not None and e.brew_ratio > 0]
    durations = [e.duration_s for e in extractions if e.duration_s is not None and e.duration_s > 0]
    cup_costs = [e.estimated_cost for e in extractions if e.estimated_cost is not None]
    total_grams = round(sum(e.dose_g for e in extractions if e.dose_g and e.dose_g > 0), 1)

    # Consumption by month & rating trend
    by_month: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"count": 0, "grams": 0.0, "ratings": []}
    )
    for e in extractions:
        mk = _ensure_utc(e.extracted_at).strftime("%Y-%m")
        by_month[mk]["count"] += 1
        if e.dose_g and e.dose_g > 0:
            by_month[mk]["grams"] += e.dose_g
        if e.tasting and e.tasting.overall_rating is not None:
            by_month[mk]["ratings"].append(e.tasting.overall_rating)

    monthly_series = [
        {
            "month": mk,
            "extractions": vals["count"],
            "grams": round(vals["grams"], 1),
            "avg_rating": round(mean(vals["ratings"]), 2) if vals["ratings"] else None,
        }
        for mk, vals in sorted(by_month.items())
    ]

    rating_trend = [
        {
            "date": _ensure_utc(e.extracted_at).strftime("%Y-%m-%d"),
            "rating": e.tasting.overall_rating,
            "coffee": e.coffee_name_snapshot or e.method,
            "ratio": e.brew_ratio,
            "duration_s": e.duration_s,
        }
        for e in extractions[-40:]
        if e.tasting and e.tasting.overall_rating is not None
    ]

    # Top coffees, roasters, origins, aromas
    coffee_ratings: dict[str, list[float]] = defaultdict(list)
    roaster_counts: Counter[str] = Counter()
    origin_counts: Counter[str] = Counter()
    aroma_counts: Counter[str] = Counter()
    method_counts: Counter[str] = Counter()

    for e in extractions:
        method_counts[e.method] += 1
        c = coffee_by_id.get(e.coffee_id) if e.coffee_id else None
        label = c.name if c else e.coffee_name_snapshot
        if label and e.tasting and e.tasting.overall_rating is not None:
            coffee_ratings[label].append(e.tasting.overall_rating)
        if c and c.roaster:
            roaster_counts[c.roaster] += 1
        if c and c.origin_country:
            origin_counts[c.origin_country] += 1
        if e.tasting:
            for a in e.tasting.aromas:
                aroma_counts[a.category] += 1

    top_coffees = sorted(
        [
            {"name": name, "avg_rating": round(mean(rs), 2), "sample_size": len(rs)}
            for name, rs in coffee_ratings.items()
        ],
        key=lambda x: (-x["avg_rating"], -x["sample_size"]),
    )[:6]

    distinct_days = len({_ensure_utc(e.extracted_at).date() for e in extractions})
    avg_daily = round(len(extractions) / distinct_days, 2) if distinct_days > 0 else 0.0

    return {
        "period": period,
        "total_extractions": len(extractions),
        "total_coffees_tasted": len(
            {
                e.coffee_id or e.coffee_name_snapshot
                for e in extractions
                if e.coffee_id or e.coffee_name_snapshot
            }
        ),
        "total_grams_brewed": total_grams,
        "avg_daily_extractions_active_days": avg_daily,
        "monthly_spend": monthly_spend,
        "yearly_spend": yearly_spend,
        "avg_cup_cost": round(mean(cup_costs), 2) if cup_costs else None,
        "avg_rating": round(mean(ratings), 2) if ratings else None,
        "rating_consistency_stddev": round(pstdev(ratings), 2) if len(ratings) >= 3 else None,
        "avg_ratio": round(mean(ratios), 2) if ratios else None,
        "avg_duration_s": round(mean(durations), 1) if durations else None,
        "monthly_series": monthly_series,
        "rating_trend": rating_trend,
        "top_coffees": top_coffees,
        "top_roasters": [{"name": k, "count": v} for k, v in roaster_counts.most_common(6)],
        "top_origins": [{"name": k, "count": v} for k, v in origin_counts.most_common(6)],
        "aroma_distribution": [
            {"category": k, "count": v} for k, v in aroma_counts.most_common(12)
        ],
        "method_distribution": [{"method": k, "count": v} for k, v in method_counts.most_common(8)],
    }


def compute_taste_profile(db: Session, user_id: str) -> dict[str, Any]:
    """Transparent statistical taste preference profile with explicit sample sizes (never confuses correlation with causation)."""
    profile = db.get(UserProfile, user_id)
    coffees = list(db.scalars(select(Coffee).where(Coffee.user_id == user_id)))
    coffee_by_id = {c.id: c for c in coffees}

    extractions = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
            .where(Extraction.user_id == user_id)
        )
    )
    rated = [e for e in extractions if e.tasting and e.tasting.overall_rating is not None]
    sample_size = len(rated)
    sufficient_data = sample_size >= 3

    # Radar axes (averages from 1-5 sensory sliders on high-rated shots >= 7.5, or all rated if few)
    fav_shots = [e for e in rated if (e.tasting.overall_rating or 0) >= 7.5] or rated

    def _avg_attr(attr: str) -> tuple[float | None, int]:
        vals = [
            getattr(e.tasting, attr)
            for e in fav_shots
            if e.tasting and getattr(e.tasting, attr) is not None
        ]
        return (round(mean(vals), 2), len(vals)) if vals else (None, 0)

    radar = []
    for axis in ("acidity", "sweetness", "body", "balance", "bitterness", "intensity"):
        val, n = _avg_attr(axis)
        radar.append(
            {
                "axis": axis,
                "score": val if val is not None else 0.0,
                "has_data": val is not None,
                "sample_size": n,
            }
        )

    def _group_scores(extractor) -> list[dict[str, Any]]:
        buckets: dict[str, list[float]] = defaultdict(list)
        for e in rated:
            key = extractor(e)
            if key and e.tasting and e.tasting.overall_rating is not None:
                buckets[key].append(e.tasting.overall_rating)
        return sorted(
            [
                {"label": k, "avg_rating": round(mean(v), 2), "sample_size": len(v)}
                for k, v in buckets.items()
            ],
            key=lambda x: (-x["avg_rating"], -x["sample_size"]),
        )[:5]

    preferred_origins = _group_scores(
        lambda e: (
            coffee_by_id[e.coffee_id].origin_country
            if e.coffee_id in coffee_by_id and coffee_by_id[e.coffee_id].origin_country
            else None
        )
    )
    preferred_processes = _group_scores(
        lambda e: (
            coffee_by_id[e.coffee_id].process
            if e.coffee_id in coffee_by_id and coffee_by_id[e.coffee_id].process
            else None
        )
    )
    preferred_roasts = _group_scores(
        lambda e: (
            coffee_by_id[e.coffee_id].roast_level
            if e.coffee_id in coffee_by_id and coffee_by_id[e.coffee_id].roast_level
            else None
        )
    )
    preferred_varietals = _group_scores(
        lambda e: (
            coffee_by_id[e.coffee_id].varietal
            if e.coffee_id in coffee_by_id and coffee_by_id[e.coffee_id].varietal
            else None
        )
    )

    # Aroma preference frequency on well-rated shots
    aroma_counter: Counter[str] = Counter()
    for e in fav_shots:
        if e.tasting:
            for a in e.tasting.aromas:
                aroma_counter[a.category] += a.intensity

    best_ratios = [e.brew_ratio for e in fav_shots if e.brew_ratio is not None and e.brew_ratio > 0]
    least_liked = sorted(
        [
            {
                "coffee": e.coffee_name_snapshot or e.method,
                "rating": e.tasting.overall_rating,
                "date": _ensure_utc(e.extracted_at).strftime("%Y-%m-%d"),
            }
            for e in rated
            if e.tasting
            and e.tasting.overall_rating is not None
            and e.tasting.overall_rating <= 5.5
        ],
        key=lambda x: x["rating"],
    )[:4]

    return {
        "sample_size": sample_size,
        "sufficient_data": sufficient_data,
        "declared_aroma_preferences": profile.aroma_preferences if profile else [],
        "declared_roast_preferences": profile.preferred_roast_levels if profile else [],
        "radar": radar,
        "preferred_origins": preferred_origins,
        "preferred_processes": preferred_processes,
        "preferred_roasts": preferred_roasts,
        "preferred_varietals": preferred_varietals,
        "preferred_aromas": [{"category": k, "weight": v} for k, v in aroma_counter.most_common(6)],
        "sweet_spot_ratio": round(mean(best_ratios), 2) if best_ratios else None,
        "sweet_spot_ratio_n": len(best_ratios),
        "least_liked": least_liked,
    }


def compute_annual_wrapped(db: Session, user_id: str, year: int) -> dict[str, Any]:
    """Annual 'Wrapped' retrospective strictly built from real logged records of the requested year."""
    start = datetime(year, 1, 1, tzinfo=UTC)
    end = datetime(year + 1, 1, 1, tzinfo=UTC)

    coffees = list(db.scalars(select(Coffee).where(Coffee.user_id == user_id)))
    coffee_by_id = {c.id: c for c in coffees}

    extractions = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
            .where(
                Extraction.user_id == user_id,
                Extraction.extracted_at >= start,
                Extraction.extracted_at < end,
            )
            .order_by(Extraction.extracted_at.asc())
        )
    )

    if not extractions:
        return {
            "year": year,
            "has_data": False,
            "total_extractions": 0,
        }

    coffee_counter: Counter[str] = Counter()
    origin_counter: Counter[str] = Counter()
    roaster_counter: Counter[str] = Counter()
    aroma_counter: Counter[str] = Counter()
    month_counter: Counter[str] = Counter()

    best_shot: Extraction | None = None
    best_rating = -1.0

    for e in extractions:
        month_counter[_ensure_utc(e.extracted_at).strftime("%Y-%m")] += 1
        c = coffee_by_id.get(e.coffee_id) if e.coffee_id else None
        if c:
            coffee_counter[c.name] += 1
            if c.origin_country:
                origin_counter[c.origin_country] += 1
            if c.roaster:
                roaster_counter[c.roaster] += 1
        elif e.coffee_name_snapshot:
            coffee_counter[e.coffee_name_snapshot] += 1

        if e.tasting:
            if e.tasting.overall_rating is not None and e.tasting.overall_rating > best_rating:
                best_rating = e.tasting.overall_rating
                best_shot = e
            for a in e.tasting.aromas:
                aroma_counter[a.descriptor] += 1

    total_grams = round(sum(e.dose_g for e in extractions if e.dose_g and e.dose_g > 0), 1)
    active_days = len({_ensure_utc(e.extracted_at).date() for e in extractions})

    return {
        "year": year,
        "has_data": True,
        "total_extractions": len(extractions),
        "active_brew_days": active_days,
        "total_grams_brewed": total_grams,
        "unique_coffees": len(coffee_counter),
        "top_coffee": coffee_counter.most_common(1)[0][0] if coffee_counter else None,
        "top_origin": origin_counter.most_common(1)[0][0] if origin_counter else None,
        "top_roaster": roaster_counter.most_common(1)[0][0] if roaster_counter else None,
        "top_aroma": aroma_counter.most_common(1)[0][0] if aroma_counter else None,
        "busiest_month": month_counter.most_common(1)[0][0] if month_counter else None,
        "highest_rated_shot": (
            {
                "coffee": best_shot.coffee_name_snapshot or best_shot.method,
                "rating": best_rating,
                "dose_g": best_shot.dose_g,
                "yield_g": best_shot.yield_g,
                "duration_s": best_shot.duration_s,
            }
            if best_shot is not None
            else None
        ),
    }
