"""Guided dial-in session endpoints integrated with the deterministic barista rule engine."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.api.v1.extractions import create_extraction
from app.core.database import get_db
from app.models.coffee import Coffee, CoffeeBag
from app.models.dial_in import DialInSession, DialInStep
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction, TastingEvaluation
from app.models.user import User, UserProfile
from app.schemas.dial_in import (
    BaristaRecommendation,
    DialInSessionCreate,
    DialInSessionResponse,
    DialInSessionUpdate,
    DialInStepCreate,
    DialInStepResponse,
)
from app.services.dashboard import serialize_extraction
from app.services.recommendations import recommend_for_extractions

router = APIRouter(prefix="/dial-in", tags=["dial-in"])


def _load_steps(
    db: Session, user: User, sessions: list[DialInSession], profile: UserProfile | None
):
    steps = [step for session in sessions for step in session.steps if step.extraction_id]
    extraction_ids = [step.extraction_id for step in steps]
    session_ids = {step.extraction_id: step.session_id for step in steps}
    ext_map: dict[str, Extraction] = {}
    if extraction_ids:
        rows = db.scalars(
            select(Extraction)
            .execution_options(populate_existing=True)
            .options(
                selectinload(Extraction.accessory_links),
                selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas),
            )
            .where(Extraction.user_id == user.id, Extraction.id.in_(extraction_ids))
        )
        ext_map = {r.id: r for r in rows}

    recommendations = recommend_for_extractions(
        db,
        user.id,
        [ext_map[key] for key in extraction_ids if key in ext_map],
        profile=profile,
        session_ids=session_ids,
    )

    return ext_map, recommendations


def _serialize_session(
    db: Session,
    user: User,
    session_obj: DialInSession,
    *,
    profile: UserProfile | None = None,
    ext_map: dict[str, Extraction] | None = None,
    recommendations: dict[str, BaristaRecommendation] | None = None,
) -> DialInSessionResponse:
    if profile is None:
        profile = db.get(UserProfile, user.id)

    if ext_map is None or recommendations is None:
        ext_map, recommendations = _load_steps(db, user, [session_obj], profile)

    serialized_steps: list[DialInStepResponse] = []
    latest_rec: BaristaRecommendation | None = None

    for step in session_obj.steps:
        ext = ext_map.get(step.extraction_id) if step.extraction_id else None
        rec: BaristaRecommendation | None = None
        if ext is not None:
            rec = recommendations[ext.id]
            latest_rec = rec
        elif step.recommendation_snapshot:
            rec = BaristaRecommendation.model_validate(step.recommendation_snapshot)
            latest_rec = rec

        serialized_steps.append(
            DialInStepResponse(
                id=step.id,
                step_number=step.step_number,
                extraction_id=step.extraction_id,
                variable_changed=step.variable_changed,
                change_notes=step.change_notes,
                extraction=serialize_extraction(ext) if ext else None,
                recommendation=rec,
                created_at=step.created_at,
            )
        )

    return DialInSessionResponse(
        id=session_obj.id,
        coffee_id=session_obj.coffee_id,
        coffee_bag_id=session_obj.coffee_bag_id,
        machine_id=session_obj.machine_id,
        grinder_id=session_obj.grinder_id,
        coffee_name_snapshot=session_obj.coffee_name_snapshot,
        method=session_obj.method,
        status=session_obj.status,
        goal_notes=session_obj.goal_notes,
        starting_dose_g=session_obj.starting_dose_g,
        starting_yield_g=session_obj.starting_yield_g,
        starting_grind_setting=session_obj.starting_grind_setting,
        reference_extraction_id=session_obj.reference_extraction_id,
        started_at=session_obj.started_at,
        completed_at=session_obj.completed_at,
        steps=serialized_steps,
        latest_recommendation=latest_rec,
        created_at=session_obj.created_at,
        updated_at=session_obj.updated_at,
    )


@router.get("", response_model=list[DialInSessionResponse])
def list_dial_in_sessions(
    status_filter: str | None = Query(default=None, alias="status"),
    coffee_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DialInSessionResponse]:
    stmt = (
        select(DialInSession)
        .options(selectinload(DialInSession.steps))
        .where(DialInSession.user_id == user.id)
    )
    if status_filter:
        stmt = stmt.where(DialInSession.status == status_filter)
    if coffee_id:
        stmt = stmt.where(DialInSession.coffee_id == coffee_id)
    stmt = stmt.order_by(DialInSession.updated_at.desc()).limit(50)
    profile = db.get(UserProfile, user.id)
    sessions = list(db.scalars(stmt))
    ext_map, recommendations = _load_steps(db, user, sessions, profile)
    return [
        _serialize_session(
            db, user, s, profile=profile, ext_map=ext_map, recommendations=recommendations
        )
        for s in sessions
    ]


@router.post("", response_model=DialInSessionResponse, status_code=status.HTTP_201_CREATED)
def create_dial_in_session(
    payload: DialInSessionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DialInSessionResponse:
    coffee_id = payload.coffee_id
    coffee: Coffee | None = None
    bag: CoffeeBag | None = None

    if payload.coffee_bag_id:
        bag = db.scalar(
            select(CoffeeBag).where(
                CoffeeBag.id == payload.coffee_bag_id, CoffeeBag.user_id == user.id
            )
        )
        if bag is None:
            raise HTTPException(status_code=404, detail="Coffee bag not found.")
        if coffee_id and bag.coffee_id != coffee_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected bag does not belong to the selected coffee.",
            )
        coffee_id = bag.coffee_id

    if coffee_id:
        coffee = db.scalar(select(Coffee).where(Coffee.id == coffee_id, Coffee.user_id == user.id))
        if coffee is None:
            raise HTTPException(status_code=404, detail="Coffee not found.")

    if payload.machine_id:
        m = db.scalar(
            select(Machine).where(Machine.id == payload.machine_id, Machine.user_id == user.id)
        )
        if m is None:
            raise HTTPException(status_code=404, detail="Machine not found.")

    if payload.grinder_id:
        g = db.scalar(
            select(Grinder).where(Grinder.id == payload.grinder_id, Grinder.user_id == user.id)
        )
        if g is None:
            raise HTTPException(status_code=404, detail="Grinder not found.")

    session_obj = DialInSession(
        user_id=user.id,
        coffee_id=coffee.id if coffee else None,
        coffee_bag_id=bag.id if bag else None,
        machine_id=payload.machine_id,
        grinder_id=payload.grinder_id,
        coffee_name_snapshot=coffee.name if coffee else None,
        method=payload.method,
        status="active",
        goal_notes=payload.goal_notes,
        starting_dose_g=payload.starting_dose_g,
        starting_yield_g=payload.starting_yield_g,
        starting_grind_setting=payload.starting_grind_setting,
    )
    db.add(session_obj)
    db.commit()
    loaded = db.scalar(
        select(DialInSession)
        .options(selectinload(DialInSession.steps))
        .where(DialInSession.id == session_obj.id, DialInSession.user_id == user.id)
    )
    return _serialize_session(db, user, loaded)  # type: ignore[arg-type]


@router.get("/{session_id}", response_model=DialInSessionResponse)
def get_dial_in_session(
    session_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DialInSessionResponse:
    session_obj = db.scalar(
        select(DialInSession)
        .options(selectinload(DialInSession.steps))
        .where(DialInSession.id == session_id, DialInSession.user_id == user.id)
    )
    if session_obj is None:
        raise HTTPException(status_code=404, detail="Dial-in session not found.")
    return _serialize_session(db, user, session_obj)


@router.post("/{session_id}/steps", response_model=DialInSessionResponse, status_code=201)
def add_dial_in_step(
    session_id: str,
    payload: DialInStepCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DialInSessionResponse:
    session_obj = db.scalar(
        select(DialInSession)
        .options(selectinload(DialInSession.steps))
        .where(DialInSession.id == session_id, DialInSession.user_id == user.id)
    )
    if session_obj is None:
        raise HTTPException(status_code=404, detail="Dial-in session not found.")

    # Inherit session coffee/bag/machine/grinder if omitted on step extraction
    effective_coffee_id = payload.extraction.coffee_id or session_obj.coffee_id
    inherited_bag_id = (
        payload.extraction.coffee_bag_id
        if payload.extraction.coffee_bag_id is not None
        else (session_obj.coffee_bag_id if effective_coffee_id == session_obj.coffee_id else None)
    )
    ext_payload = payload.extraction.model_copy(
        update={
            "method": (
                payload.extraction.method
                if "method" in payload.extraction.model_fields_set
                else session_obj.method
            ),
            "coffee_id": effective_coffee_id,
            "coffee_bag_id": inherited_bag_id,
            "machine_id": payload.extraction.machine_id or session_obj.machine_id,
            "grinder_id": payload.extraction.grinder_id or session_obj.grinder_id,
        }
    )
    created_ext = create_extraction(ext_payload, user=user, db=db)

    next_number = (max((s.step_number for s in session_obj.steps), default=0)) + 1
    step = DialInStep(
        session_id=session_obj.id,
        step_number=next_number,
        extraction_id=created_ext.id,
        variable_changed=payload.variable_changed,
        change_notes=payload.change_notes,
    )
    if session_obj.status == "paused":
        session_obj.status = "active"
    session_obj.steps.append(step)
    db.flush()
    result = _serialize_session(db, user, session_obj)
    if result.latest_recommendation:
        step.recommendation_snapshot = result.latest_recommendation.model_dump()
    db.commit()
    return result


@router.patch("/{session_id}", response_model=DialInSessionResponse)
def update_dial_in_session(
    session_id: str,
    payload: DialInSessionUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DialInSessionResponse:
    session_obj = db.scalar(
        select(DialInSession)
        .options(selectinload(DialInSession.steps))
        .where(DialInSession.id == session_id, DialInSession.user_id == user.id)
    )
    if session_obj is None:
        raise HTTPException(status_code=404, detail="Dial-in session not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "reference_extraction_id" in updates and updates["reference_extraction_id"] is not None:
        ref_ext = db.scalar(
            select(Extraction).where(
                Extraction.id == updates["reference_extraction_id"],
                Extraction.user_id == user.id,
            )
        )
        if ref_ext is None:
            raise HTTPException(status_code=404, detail="Reference extraction not found.")
        ref_ext.is_reference = True
        db.add(ref_ext)

    for key, value in updates.items():
        setattr(session_obj, key, value)

    if updates.get("status") == "completed" and session_obj.completed_at is None:
        session_obj.completed_at = datetime.now(UTC)
    elif updates.get("status") == "active":
        session_obj.completed_at = None

    db.add(session_obj)
    db.commit()
    refreshed = db.scalar(
        select(DialInSession)
        .options(selectinload(DialInSession.steps))
        .where(DialInSession.id == session_obj.id, DialInSession.user_id == user.id)
    )
    return _serialize_session(db, user, refreshed)  # type: ignore[arg-type]


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dial_in_session(
    session_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    session_obj = db.scalar(
        select(DialInSession).where(
            DialInSession.id == session_id, DialInSession.user_id == user.id
        )
    )
    if session_obj is None:
        raise HTTPException(status_code=404, detail="Dial-in session not found.")
    db.delete(session_obj)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
