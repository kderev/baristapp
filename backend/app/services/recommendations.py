"""Load user-owned context for journal, dashboard, coach and ordered dial-in steps."""

from collections.abc import Sequence

from sqlalchemy import or_, select, tuple_
from sqlalchemy.orm import Session, aliased, joinedload

from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction, TastingEvaluation
from app.models.user import UserProfile
from app.schemas.dial_in import BaristaRecommendation
from app.services.barista_rules import generate_barista_recommendation


def _history(
    db: Session, user_id: str, ids: list[str]
) -> dict[str, tuple[Extraction | None, Extraction | None]]:
    # Resolve only the immediate predecessor and best baseline per row, even for
    # long journals. Creation time breaks ties on imported or backdated shots.
    prior = aliased(Extraction)
    earlier = (
        select(prior.id)
        .where(
            prior.user_id == user_id,
            prior.coffee_id == Extraction.coffee_id,
            prior.method == Extraction.method,
            tuple_(prior.extracted_at, prior.created_at, prior.id)
            < tuple_(Extraction.extracted_at, Extraction.created_at, Extraction.id),
        )
        .correlate(Extraction)
    )
    recent = (prior.extracted_at.desc(), prior.created_at.desc(), prior.id.desc())
    rating = TastingEvaluation.overall_rating
    best = (
        earlier.outerjoin(prior.tasting)
        .where(or_(prior.is_reference.is_(True), rating >= 8.5))
        .order_by(prior.is_reference.desc(), rating.desc(), *recent)
    )
    pairs = db.execute(
        select(
            Extraction.id,
            earlier.order_by(*recent).limit(1).scalar_subquery(),
            best.limit(1).scalar_subquery(),
        ).where(
            Extraction.user_id == user_id, Extraction.id.in_(ids), Extraction.coffee_id.is_not(None)
        )
    ).all()
    related_ids = {key for _, prev, ref in pairs for key in (prev, ref) if key}
    related = (
        {
            row.id: row
            for row in db.scalars(
                select(Extraction)
                .options(joinedload(Extraction.tasting))
                .where(Extraction.user_id == user_id, Extraction.id.in_(related_ids))
            )
        }
        if related_ids
        else {}
    )
    return {key: (related.get(prev), related.get(ref)) for key, prev, ref in pairs}


def recommend_for_extractions(
    db: Session,
    user_id: str,
    extractions: Sequence[Extraction],
    *,
    profile: UserProfile | None = None,
    locale: str | None = None,
    session_ids: dict[str, str] | None = None,
) -> dict[str, BaristaRecommendation]:
    """Batch load a single extraction or a dial-in session in step order."""
    if not extractions:
        return {}
    if any(row.user_id != user_id for row in extractions):
        raise ValueError("Extraction owner mismatch")
    profile = profile or db.get(UserProfile, user_id)

    def owned(model, keys):
        ids = {key for key in keys if key}
        if not ids:
            return {}
        return {
            row.id: row
            for row in db.scalars(select(model).where(model.user_id == user_id, model.id.in_(ids)))
        }

    coffees = owned(Coffee, (e.coffee_id for e in extractions))
    bags = owned(CoffeeBag, (e.coffee_bag_id for e in extractions))
    machines = owned(Machine, (e.machine_id for e in extractions))
    grinders = owned(Grinder, (e.grinder_id for e in extractions))
    history = _history(db, user_id, [e.id for e in extractions]) if coffees else {}
    steps: dict[tuple[str, str, str], list[Extraction]] = {}
    results = {}
    for ext in extractions:
        previous, reference = history.get(ext.id, (None, None))
        # Prefer earlier steps over an unrelated journal entry between attempts.
        earlier = steps.setdefault(((session_ids or {}).get(ext.id, ""), ext.coffee_id, ext.method), []) if ext.coffee_id else []
        prior = [e for e in reversed(earlier) if e.extracted_at <= ext.extracted_at]
        if not prior and previous:
            prior = [previous]
        results[ext.id] = generate_barista_recommendation(
            ext,
            coffee=coffees.get(ext.coffee_id),
            bag=bags.get(ext.coffee_bag_id),
            machine=machines.get(ext.machine_id),
            grinder=grinders.get(ext.grinder_id),
            profile=profile,
            same_coffee_count=1 + len(prior),
            locale=locale or (profile.locale if profile else "fr"),
            previous_extractions=prior,
            reference_extraction=reference,
        )
        earlier.append(ext)
    return results


def recommend_for_extraction(
    db: Session,
    user_id: str,
    extraction: Extraction,
    *,
    profile: UserProfile | None = None,
    locale: str | None = None,
) -> BaristaRecommendation:
    return recommend_for_extractions(db, user_id, [extraction], profile=profile, locale=locale)[
        extraction.id
    ]
