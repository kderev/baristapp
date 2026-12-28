"""Extraction journal, tasting evaluation, prefill, duplicate, and comparison endpoints."""

from __future__ import annotations

from datetime import UTC, date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.api.v1.uploads import commit_with_photo_cleanup
from app.core.config import Settings, get_settings
from app.core.database import get_db, matches_text
from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Accessory, Grinder, Machine
from app.models.extraction import (
    Extraction,
    ExtractionAccessory,
    TastingAroma,
    TastingEvaluation,
)
from app.models.upload import UploadedFile
from app.models.user import User, UserProfile
from app.schemas.extraction import (
    ExtractionCreate,
    ExtractionPrefillResponse,
    ExtractionResponse,
    ExtractionUpdate,
    TastingEvaluationInput,
)
from app.services.calculations import (
    apply_stock_delta,
    compute_avg_flow_rate,
    compute_brew_ratio,
)
from app.services.dashboard import serialize_extraction

router = APIRouter(prefix="/extractions", tags=["extractions"])


def _extraction_query_options():
    return (
        selectinload(Extraction.accessory_links),
        selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas),
    )


def _resolve_owned_refs(
    db: Session,
    user_id: str,
    coffee_id: str | None,
    coffee_bag_id: str | None,
    machine_id: str | None,
    grinder_id: str | None,
    photo_id: str | None,
) -> tuple[Coffee | None, CoffeeBag | None, Machine | None, Grinder | None]:
    coffee: Coffee | None = None
    bag: CoffeeBag | None = None
    machine: Machine | None = None
    grinder: Grinder | None = None

    if coffee_bag_id:
        bag = db.scalar(
            select(CoffeeBag).where(CoffeeBag.id == coffee_bag_id, CoffeeBag.user_id == user_id)
        )
        if bag is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Coffee bag not found."
            )
        if coffee_id and bag.coffee_id != coffee_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected bag does not belong to the selected coffee.",
            )
        coffee_id = bag.coffee_id

    if coffee_id:
        coffee = db.scalar(select(Coffee).where(Coffee.id == coffee_id, Coffee.user_id == user_id))
        if coffee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee not found.")

    if machine_id:
        machine = db.scalar(
            select(Machine).where(Machine.id == machine_id, Machine.user_id == user_id)
        )
        if machine is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found.")

    if grinder_id:
        grinder = db.scalar(
            select(Grinder).where(Grinder.id == grinder_id, Grinder.user_id == user_id)
        )
        if grinder is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grinder not found.")

    if photo_id:
        photo = db.scalar(
            select(UploadedFile.id).where(
                UploadedFile.id == photo_id, UploadedFile.user_id == user_id
            )
        )
        if photo is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found.")

    return coffee, bag, machine, grinder


def _apply_accessories(
    db: Session, extraction: Extraction, user_id: str, accessory_ids: list[str]
) -> None:
    extraction.accessory_links.clear()
    db.flush()
    if not accessory_ids:
        return
    unique_ids = list(dict.fromkeys(accessory_ids))
    rows = list(
        db.scalars(
            select(Accessory).where(Accessory.user_id == user_id, Accessory.id.in_(unique_ids))
        )
    )
    by_id = {r.id: r for r in rows}
    seen_names: set[str] = set()
    for acc_id in unique_ids:
        acc = by_id.get(acc_id)
        if acc is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Accessory not found."
            )
        if acc.name in seen_names:
            continue
        seen_names.add(acc.name)
        extraction.accessory_links.append(
            ExtractionAccessory(
                extraction_id=extraction.id,
                accessory_id=acc.id,
                accessory_name_snapshot=acc.name,
            )
        )


def _upsert_tasting(db: Session, extraction: Extraction, payload: TastingEvaluationInput) -> None:
    evaluation = extraction.tasting
    if evaluation is None:
        evaluation = TastingEvaluation(extraction_id=extraction.id)
        db.add(evaluation)
        db.flush()
        extraction.tasting = evaluation

    data = payload.model_dump(exclude={"aromas"})
    for key, value in data.items():
        setattr(evaluation, key, value)

    evaluation.aromas.clear()
    db.flush()
    for aroma in payload.aromas:
        evaluation.aromas.append(
            TastingAroma(
                evaluation_id=evaluation.id,
                category=aroma.category,
                descriptor=aroma.descriptor.strip(),
                intensity=aroma.intensity,
            )
        )


def _recompute_metrics(
    extraction: Extraction,
    bag: CoffeeBag | None,
    *,
    machine: Machine | None = None,
    grinder: Grinder | None = None,
    db: Session | None = None,
) -> None:
    from app.services.budget import compute_extraction_costs, get_or_create_budget_settings

    extraction.brew_ratio = compute_brew_ratio(extraction.dose_g, extraction.yield_g)
    extraction.avg_flow_rate_g_s = compute_avg_flow_rate(extraction.yield_g, extraction.duration_s)
    settings = get_or_create_budget_settings(db, extraction.user_id) if db is not None else None
    bean_c, direct_c, full_c, cur = compute_extraction_costs(
        dose_g=extraction.dose_g,
        bag=bag,
        machine=machine,
        grinder=grinder,
        extra_ingredients_cost=extraction.extra_ingredients_cost,
        consumables_cost=extraction.consumables_cost,
        settings=settings,
    )
    extraction.estimated_cost = bean_c
    extraction.direct_cost = direct_c
    extraction.full_cost = full_c
    extraction.estimated_cost_currency = cur


@router.get("/prefill", response_model=ExtractionPrefillResponse)
def get_extraction_prefill(
    coffee_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExtractionPrefillResponse:
    profile = db.get(UserProfile, user.id)
    default_timer = profile.default_timer_convention if profile else "pump_start"

    default_machine = db.scalar(
        select(Machine)
        .where(Machine.user_id == user.id, Machine.is_archived.is_(False))
        .order_by(Machine.is_default.desc(), Machine.created_at.desc())
        .limit(1)
    )
    default_grinder = db.scalar(
        select(Grinder)
        .where(Grinder.user_id == user.id, Grinder.is_archived.is_(False))
        .order_by(Grinder.is_default.desc(), Grinder.created_at.desc())
        .limit(1)
    )

    candidate: Extraction | None = None
    source: str = "defaults"

    if coffee_id:
        candidate = db.scalar(
            select(Extraction)
            .options(*_extraction_query_options())
            .where(Extraction.user_id == user.id, Extraction.coffee_id == coffee_id)
            .order_by(Extraction.extracted_at.desc())
            .limit(1)
        )
        if candidate is not None:
            source = "last_coffee_extraction"

    if candidate is None:
        candidate = db.scalar(
            select(Extraction)
            .options(*_extraction_query_options())
            .where(Extraction.user_id == user.id)
            .order_by(Extraction.extracted_at.desc())
            .limit(1)
        )
        if candidate is not None:
            source = "last_extraction"

    if candidate is None:
        return ExtractionPrefillResponse(
            source="defaults",
            coffee_id=coffee_id,
            machine_id=default_machine.id if default_machine else None,
            grinder_id=default_grinder.id if default_grinder else None,
            timer_convention=default_timer,
        )

    # Resolve active non-archived machine/grinder; NEVER carry grind_setting across different grinders
    resolved_machine_id = candidate.machine_id
    if resolved_machine_id:
        m = db.scalar(
            select(Machine).where(
                Machine.id == resolved_machine_id,
                Machine.user_id == user.id,
                Machine.is_archived.is_(False),
            )
        )
        if m is None:
            resolved_machine_id = default_machine.id if default_machine else None
    elif default_machine:
        resolved_machine_id = default_machine.id

    resolved_grinder_id = candidate.grinder_id
    same_grinder = False
    if resolved_grinder_id:
        g = db.scalar(
            select(Grinder).where(
                Grinder.id == resolved_grinder_id,
                Grinder.user_id == user.id,
                Grinder.is_archived.is_(False),
            )
        )
        if g is not None:
            same_grinder = True
        else:
            resolved_grinder_id = default_grinder.id if default_grinder else None
    elif default_grinder:
        resolved_grinder_id = default_grinder.id

    effective_coffee_id = coffee_id or candidate.coffee_id
    resolved_bag_id: str | None = None
    if candidate.coffee_bag_id and candidate.coffee_id == effective_coffee_id:
        bag = db.scalar(
            select(CoffeeBag).where(
                CoffeeBag.id == candidate.coffee_bag_id,
                CoffeeBag.user_id == user.id,
                CoffeeBag.status != "finished",
            )
        )
        if bag is not None:
            resolved_bag_id = bag.id
    elif effective_coffee_id:
        # Requested coffee has no prior extractions yet: pick its own active/unopened bag if any
        own_bag = db.scalar(
            select(CoffeeBag)
            .where(
                CoffeeBag.coffee_id == effective_coffee_id,
                CoffeeBag.user_id == user.id,
                CoffeeBag.status != "finished",
            )
            .order_by(CoffeeBag.created_at.desc())
            .limit(1)
        )
        if own_bag is not None:
            resolved_bag_id = own_bag.id

    return ExtractionPrefillResponse(
        source=source,  # type: ignore[arg-type]
        coffee_id=effective_coffee_id,
        coffee_bag_id=resolved_bag_id,
        machine_id=resolved_machine_id,
        grinder_id=resolved_grinder_id,
        grind_setting=candidate.grind_setting if same_grinder else None,
        dose_g=candidate.dose_g,
        yield_g=candidate.yield_g,
        method=candidate.method,
        temperature_label=candidate.temperature_label,
        basket_type=candidate.basket_type,
        water_type=candidate.water_type,
        timer_convention=candidate.timer_convention or default_timer,
        accessory_ids=[
            link.accessory_id for link in candidate.accessory_links if link.accessory_id
        ],
    )


@router.get("/compare", response_model=list[ExtractionResponse])
def compare_extractions(
    ids: list[str] = Query(min_length=2, max_length=6),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ExtractionResponse]:
    rows = list(
        db.scalars(
            select(Extraction)
            .options(*_extraction_query_options())
            .where(Extraction.user_id == user.id, Extraction.id.in_(ids))
            .order_by(Extraction.extracted_at.desc())
        )
    )
    return [serialize_extraction(r) for r in rows]


@router.get("", response_model=list[ExtractionResponse])
def list_extractions(
    coffee_id: str | None = Query(default=None),
    coffee_bag_id: str | None = Query(default=None),
    machine_id: str | None = Query(default=None),
    grinder_id: str | None = Query(default=None),
    method: str | None = Query(default=None),
    favorite_only: bool = Query(default=False),
    reference_only: bool = Query(default=False),
    q: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ExtractionResponse]:
    stmt = (
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.user_id == user.id)
    )
    if coffee_id:
        stmt = stmt.where(Extraction.coffee_id == coffee_id)
    if coffee_bag_id:
        stmt = stmt.where(Extraction.coffee_bag_id == coffee_bag_id)
    if machine_id:
        stmt = stmt.where(Extraction.machine_id == machine_id)
    if grinder_id:
        stmt = stmt.where(Extraction.grinder_id == grinder_id)
    if method:
        stmt = stmt.where(Extraction.method == method)
    if favorite_only:
        stmt = stmt.where(Extraction.is_favorite.is_(True))
    if reference_only:
        stmt = stmt.where(Extraction.is_reference.is_(True))
    if q and (term := q.strip()):
        stmt = stmt.where(
            or_(
                matches_text(
                    term,
                    Extraction.coffee_name_snapshot,
                    Extraction.notes,
                    Extraction.grinder_name_snapshot,
                ),
                Extraction.tasting.has(
                    or_(
                        matches_text(term, TastingEvaluation.tasting_notes),
                        TastingEvaluation.aromas.any(matches_text(term, TastingAroma.descriptor)),
                    )
                ),
            )
        )

    stmt = stmt.order_by(
        Extraction.extracted_at.desc(), Extraction.created_at.desc(), Extraction.id.desc()
    ).offset(offset).limit(limit)
    rows = list(db.scalars(stmt))
    return [serialize_extraction(r) for r in rows]


@router.post("", response_model=ExtractionResponse, status_code=status.HTTP_201_CREATED)
def create_extraction(
    payload: ExtractionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExtractionResponse:
    replay_query = select(Extraction).options(*_extraction_query_options()).where(
        Extraction.user_id == user.id, Extraction.client_id == payload.client_id
    )
    if payload.client_id and (existing := db.scalar(replay_query)):
        return serialize_extraction(existing)

    coffee, bag, machine, grinder = _resolve_owned_refs(
        db,
        user.id,
        payload.coffee_id,
        payload.coffee_bag_id,
        payload.machine_id,
        payload.grinder_id,
        payload.photo_id,
    )

    extraction = Extraction(
        user_id=user.id,
        client_id=payload.client_id,
        extracted_at=payload.extracted_at or datetime.now(UTC),
        coffee_id=coffee.id if coffee else None,
        coffee_bag_id=bag.id if bag else None,
        machine_id=machine.id if machine else None,
        grinder_id=grinder.id if grinder else None,
        coffee_name_snapshot=coffee.name if coffee else None,
        machine_name_snapshot=machine.display_label if machine else None,
        grinder_name_snapshot=grinder.display_label if grinder else None,
        grinder_unit_snapshot=grinder.adjustment_unit if grinder else None,
        method=payload.method,
        grind_setting=payload.grind_setting,
        dose_g=payload.dose_g,
        yield_g=payload.yield_g,
        duration_s=payload.duration_s,
        timer_convention=payload.timer_convention,
        preinfusion_s=payload.preinfusion_s,
        temperature_label=payload.temperature_label,
        pressure_bar=payload.pressure_bar,
        basket_type=payload.basket_type,
        water_type=payload.water_type,
        puck_prep_quality=payload.puck_prep_quality,
        notes=payload.notes,
        photo_id=payload.photo_id,
        is_favorite=payload.is_favorite,
        is_reference=payload.is_reference,
        drink_type=payload.drink_type,
        extra_ingredients_cost=payload.extra_ingredients_cost,
        consumables_cost=payload.consumables_cost,
        academy_exercise_id=payload.academy_exercise_id,
    )
    _recompute_metrics(extraction, bag, machine=machine, grinder=grinder, db=db)

    db.add(extraction)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        if payload.client_id and (existing := db.scalar(replay_query)):
            return serialize_extraction(existing)
        raise

    if payload.academy_exercise_id:
        from app.models.progression import AcademyExerciseSession

        active_session = db.scalar(
            select(AcademyExerciseSession)
            .where(
                AcademyExerciseSession.user_id == user.id,
                AcademyExerciseSession.exercise_id == payload.academy_exercise_id,
                AcademyExerciseSession.status == "active",
            )
            .order_by(AcademyExerciseSession.started_at.desc())
            .limit(1)
        )
        if active_session is not None:
            ids = list(active_session.linked_extraction_ids or [])
            if extraction.id not in ids:
                ids.append(extraction.id)
                active_session.linked_extraction_ids = ids
                db.add(active_session)

    if payload.accessory_ids:
        _apply_accessories(db, extraction, user.id, payload.accessory_ids)

    if payload.tasting is not None:
        _upsert_tasting(db, extraction, payload.tasting)

    # Automatic bag stock deduction when bag and positive dose are specified
    if bag is not None and payload.dose_g is not None and payload.dose_g > 0:
        bag.remaining_weight_g = apply_stock_delta(
            bag.remaining_weight_g, -payload.dose_g, bag.initial_weight_g
        )
        if bag.status == "unopened":
            bag.status = "active"
            if bag.opened_date is None:
                bag.opened_date = date.today()
        db.add(bag)

    if coffee is not None and coffee.status == "in_stock":
        coffee.status = "active"
        db.add(coffee)

    db.commit()
    loaded = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction.id)
    )
    return serialize_extraction(loaded)  # type: ignore[arg-type]


@router.get("/{extraction_id}", response_model=ExtractionResponse)
def get_extraction(
    extraction_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExtractionResponse:
    extraction = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if extraction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extraction not found.")
    return serialize_extraction(extraction)


@router.get("/{extraction_id}/recommendation")
def get_extraction_recommendation(
    extraction_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.services.recommendations import recommend_for_extraction

    extraction = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if extraction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extraction not found.")

    return recommend_for_extraction(db, user.id, extraction)


@router.patch("/{extraction_id}", response_model=ExtractionResponse)
def update_extraction(
    extraction_id: str,
    payload: ExtractionUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExtractionResponse:
    extraction = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if extraction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extraction not found.")

    old_bag_id = extraction.coffee_bag_id
    old_dose = extraction.dose_g or 0.0

    updates = payload.model_dump(exclude_unset=True)
    accessory_ids = updates.pop("accessory_ids", None)
    tasting_data = updates.pop("tasting", None)

    new_coffee_id = updates.get("coffee_id", extraction.coffee_id)
    new_bag_id = updates.get("coffee_bag_id", extraction.coffee_bag_id)
    new_machine_id = updates.get("machine_id", extraction.machine_id)
    new_grinder_id = updates.get("grinder_id", extraction.grinder_id)
    new_photo_id = updates.get("photo_id", extraction.photo_id)

    coffee, bag, machine, grinder = _resolve_owned_refs(
        db, user.id, new_coffee_id, new_bag_id, new_machine_id, new_grinder_id, new_photo_id
    )

    for key, value in updates.items():
        setattr(extraction, key, value)

    if "coffee_id" in updates or "coffee_bag_id" in updates:
        extraction.coffee_id = coffee.id if coffee else None
        extraction.coffee_bag_id = bag.id if bag else None
        if coffee is not None:
            extraction.coffee_name_snapshot = coffee.name
    if "machine_id" in updates and machine is not None:
        extraction.machine_name_snapshot = machine.display_label
    if "grinder_id" in updates and grinder is not None:
        extraction.grinder_name_snapshot = grinder.display_label
        extraction.grinder_unit_snapshot = grinder.adjustment_unit

    _recompute_metrics(extraction, bag, machine=machine, grinder=grinder, db=db)

    if accessory_ids is not None:
        _apply_accessories(db, extraction, user.id, accessory_ids)

    if tasting_data is not None:
        _upsert_tasting(db, extraction, TastingEvaluationInput.model_validate(tasting_data))

    # Reconcile bag stock when dose or bag changed
    new_dose = extraction.dose_g or 0.0
    if old_bag_id == extraction.coffee_bag_id:
        if bag is not None and new_dose != old_dose:
            bag.remaining_weight_g = apply_stock_delta(
                bag.remaining_weight_g, old_dose - new_dose, bag.initial_weight_g
            )
            db.add(bag)
    else:
        if old_bag_id and old_dose > 0:
            old_bag = db.scalar(
                select(CoffeeBag).where(CoffeeBag.id == old_bag_id, CoffeeBag.user_id == user.id)
            )
            if old_bag is not None:
                old_bag.remaining_weight_g = apply_stock_delta(
                    old_bag.remaining_weight_g, old_dose, old_bag.initial_weight_g
                )
                db.add(old_bag)
        if bag is not None and new_dose > 0:
            bag.remaining_weight_g = apply_stock_delta(
                bag.remaining_weight_g, -new_dose, bag.initial_weight_g
            )
            db.add(bag)

    db.add(extraction)
    db.commit()
    loaded = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction.id)
    )
    return serialize_extraction(loaded)  # type: ignore[arg-type]


@router.put("/{extraction_id}/tasting", response_model=ExtractionResponse)
def upsert_extraction_tasting(
    extraction_id: str,
    payload: TastingEvaluationInput,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExtractionResponse:
    extraction = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if extraction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extraction not found.")

    _upsert_tasting(db, extraction, payload)
    db.commit()
    loaded = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction.id)
    )
    return serialize_extraction(loaded)  # type: ignore[arg-type]


@router.post(
    "/{extraction_id}/duplicate",
    response_model=ExtractionResponse,
    status_code=status.HTTP_201_CREATED,
)
def duplicate_extraction(
    extraction_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExtractionResponse:
    original = db.scalar(
        select(Extraction)
        .options(*_extraction_query_options())
        .where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if original is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extraction not found.")

    bag = (
        db.scalar(
            select(CoffeeBag).where(
                CoffeeBag.id == original.coffee_bag_id, CoffeeBag.user_id == user.id
            )
        )
        if original.coffee_bag_id
        else None
    )

    copy = Extraction(
        user_id=user.id,
        extracted_at=datetime.now(UTC),
        coffee_id=original.coffee_id,
        coffee_bag_id=original.coffee_bag_id,
        machine_id=original.machine_id,
        grinder_id=original.grinder_id,
        coffee_name_snapshot=original.coffee_name_snapshot,
        machine_name_snapshot=original.machine_name_snapshot,
        grinder_name_snapshot=original.grinder_name_snapshot,
        grinder_unit_snapshot=original.grinder_unit_snapshot,
        method=original.method,
        grind_setting=original.grind_setting,
        dose_g=original.dose_g,
        yield_g=original.yield_g,
        duration_s=original.duration_s,
        timer_convention=original.timer_convention,
        preinfusion_s=original.preinfusion_s,
        temperature_label=original.temperature_label,
        pressure_bar=original.pressure_bar,
        basket_type=original.basket_type,
        water_type=original.water_type,
        puck_prep_quality=original.puck_prep_quality,
        notes=original.notes,
        drink_type=original.drink_type,
        extra_ingredients_cost=original.extra_ingredients_cost,
        consumables_cost=original.consumables_cost,
        is_favorite=False,
        is_reference=False,
    )
    machine = db.scalar(select(Machine).where(Machine.id == original.machine_id, Machine.user_id == user.id)) if original.machine_id else None
    grinder = db.scalar(select(Grinder).where(Grinder.id == original.grinder_id, Grinder.user_id == user.id)) if original.grinder_id else None
    _recompute_metrics(copy, bag, machine=machine, grinder=grinder, db=db)
    db.add(copy)
    db.flush()

    for link in original.accessory_links:
        copy.accessory_links.append(
            ExtractionAccessory(
                extraction_id=copy.id,
                accessory_id=link.accessory_id,
                accessory_name_snapshot=link.accessory_name_snapshot,
            )
        )

    if bag is not None and copy.dose_g is not None and copy.dose_g > 0:
        bag.remaining_weight_g = apply_stock_delta(
            bag.remaining_weight_g, -copy.dose_g, bag.initial_weight_g
        )
        if bag.status == "unopened":
            bag.status = "active"
            if bag.opened_date is None:
                bag.opened_date = date.today()
        db.add(bag)

    db.commit()
    loaded = db.scalar(
        select(Extraction).options(*_extraction_query_options()).where(Extraction.id == copy.id)
    )
    return serialize_extraction(loaded)  # type: ignore[arg-type]


@router.delete("/{extraction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_extraction(
    extraction_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    extraction = db.scalar(
        select(Extraction).where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if extraction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extraction not found.")

    # Restore bag weight on accidental deletion
    if extraction.coffee_bag_id and extraction.dose_g and extraction.dose_g > 0:
        bag = db.scalar(
            select(CoffeeBag).where(
                CoffeeBag.id == extraction.coffee_bag_id, CoffeeBag.user_id == user.id
            )
        )
        if bag is not None:
            bag.remaining_weight_g = apply_stock_delta(
                bag.remaining_weight_g, extraction.dose_g, bag.initial_weight_g
            )
            db.add(bag)

    db.delete(extraction)
    commit_with_photo_cleanup(db, user.id, extraction.photo_id, settings)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
