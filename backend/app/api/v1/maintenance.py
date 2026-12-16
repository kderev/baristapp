"""Equipment maintenance schedules, due reminders (by days or shot count), and logbook endpoints."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.extraction import Extraction
from app.models.progression import MaintenanceLog, MaintenanceSchedule
from app.models.user import User
from app.schemas.progression import (
    MaintenanceLogCreate,
    MaintenanceLogResponse,
    MaintenanceScheduleCreate,
    MaintenanceScheduleStatus,
)

router = APIRouter(prefix="/maintenance", tags=["maintenance"])


def _ensure_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


def _schedule_counts(db: Session, user_id: str, rows: list[MaintenanceSchedule]) -> dict[str, int]:
    if not rows:
        return {}
    schedule = MaintenanceSchedule
    match = or_(
        schedule.equipment_id.is_(None),
        schedule.equipment_id == "",
        schedule.equipment_kind.not_in(("machine", "grinder")),
        and_(schedule.equipment_kind == "machine", schedule.equipment_id == Extraction.machine_id),
        and_(schedule.equipment_kind == "grinder", schedule.equipment_id == Extraction.grinder_id),
    )
    return dict(
        db.execute(
            select(schedule.id, func.count(Extraction.id))
            .outerjoin(
                Extraction,
                and_(
                    Extraction.user_id == user_id,
                    match,
                    Extraction.extracted_at
                    >= func.coalesce(schedule.last_performed_at, schedule.created_at),
                ),
            )
            .where(schedule.user_id == user_id, schedule.id.in_([s.id for s in rows]))
            .group_by(schedule.id)
        ).all()
    )


def evaluate_schedules(
    db: Session, user_id: str, rows: list[MaintenanceSchedule]
) -> list[MaintenanceScheduleStatus]:
    counts = _schedule_counts(db, user_id, rows)
    return [evaluate_schedule_status(db, user_id, s, counts[s.id]) for s in rows]


def evaluate_schedule_status(
    db: Session,
    user_id: str,
    sched: MaintenanceSchedule,
    shots_since: int | None = None,
) -> MaintenanceScheduleStatus:
    now = datetime.now(UTC)
    ref_time = (
        _ensure_utc(sched.last_performed_at)
        if sched.last_performed_at
        else _ensure_utc(sched.created_at)
    )
    days_since = max(0, (now - ref_time).days) if sched.last_performed_at else None

    if shots_since is None:
        shots_since = _schedule_counts(db, user_id, [sched])[sched.id]

    is_due = False
    due_reason: str | None = None
    if sched.interval_days is not None:
        elapsed = (now - ref_time).days
        if elapsed >= sched.interval_days:
            is_due = True
            due_reason = f"{elapsed}d / {sched.interval_days}d"
    if (
        not is_due
        and sched.interval_extractions is not None
        and shots_since >= sched.interval_extractions
    ):
        is_due = True
        due_reason = f"{shots_since} / {sched.interval_extractions} shots"

    return MaintenanceScheduleStatus(
        id=sched.id,
        task_type=sched.task_type,
        title=sched.title,
        equipment_kind=sched.equipment_kind,
        equipment_id=sched.equipment_id,
        equipment_name_snapshot=sched.equipment_name_snapshot,
        interval_days=sched.interval_days,
        interval_extractions=sched.interval_extractions,
        last_performed_at=sched.last_performed_at,
        notes=sched.notes,
        days_since_last=days_since,
        extractions_since_last=shots_since,
        is_due=is_due,
        due_reason=due_reason,
    )


@router.get("/schedules", response_model=list[MaintenanceScheduleStatus])
def list_schedules(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MaintenanceScheduleStatus]:
    rows = list(
        db.scalars(
            select(MaintenanceSchedule)
            .where(MaintenanceSchedule.user_id == user.id, MaintenanceSchedule.is_active.is_(True))
            .order_by(MaintenanceSchedule.created_at.desc())
        )
    )
    statuses = evaluate_schedules(db, user.id, rows)
    return sorted(statuses, key=lambda x: (not x.is_due, x.title.lower()))


def _verify_equipment_owner(
    db: Session,
    user_id: str,
    equipment_kind: str,
    equipment_id: str | None,
) -> None:
    if not equipment_id:
        return
    from app.models.equipment import Grinder, Machine

    if equipment_kind == "machine":
        exists = db.scalar(
            select(Machine.id).where(Machine.id == equipment_id, Machine.user_id == user_id)
        )
        if exists is None:
            raise HTTPException(status_code=404, detail="Machine not found.")
    elif equipment_kind == "grinder":
        exists = db.scalar(
            select(Grinder.id).where(Grinder.id == equipment_id, Grinder.user_id == user_id)
        )
        if exists is None:
            raise HTTPException(status_code=404, detail="Grinder not found.")


@router.post("/schedules", response_model=MaintenanceScheduleStatus, status_code=201)
def create_schedule(
    payload: MaintenanceScheduleCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MaintenanceScheduleStatus:
    _verify_equipment_owner(db, user.id, payload.equipment_kind, payload.equipment_id)
    sched = MaintenanceSchedule(user_id=user.id, **payload.model_dump())
    db.add(sched)
    db.commit()
    db.refresh(sched)
    return evaluate_schedule_status(db, user.id, sched)


@router.delete("/schedules/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(
    schedule_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    sched = db.scalar(
        select(MaintenanceSchedule).where(
            MaintenanceSchedule.id == schedule_id, MaintenanceSchedule.user_id == user.id
        )
    )
    if sched is None:
        raise HTTPException(status_code=404, detail="Schedule not found.")
    db.delete(sched)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/logs", response_model=list[MaintenanceLogResponse])
def list_logs(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MaintenanceLogResponse]:
    rows = db.scalars(
        select(MaintenanceLog)
        .where(MaintenanceLog.user_id == user.id)
        .order_by(MaintenanceLog.performed_at.desc())
        .limit(100)
    )
    return [MaintenanceLogResponse.model_validate(r) for r in rows]


@router.post("/logs", response_model=MaintenanceLogResponse, status_code=201)
def create_log(
    payload: MaintenanceLogCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MaintenanceLogResponse:
    _verify_equipment_owner(db, user.id, payload.equipment_kind, payload.equipment_id)
    performed_at = payload.performed_at or datetime.now(UTC)
    next_due = payload.next_due_date

    if payload.schedule_id:
        sched = db.scalar(
            select(MaintenanceSchedule).where(
                MaintenanceSchedule.id == payload.schedule_id,
                MaintenanceSchedule.user_id == user.id,
            )
        )
        if sched is None:
            raise HTTPException(status_code=404, detail="Schedule not found.")
        sched.last_performed_at = performed_at
        if next_due is None and sched.interval_days:
            next_due = (performed_at + timedelta(days=sched.interval_days)).date()
        db.add(sched)

    log = MaintenanceLog(
        user_id=user.id,
        schedule_id=payload.schedule_id,
        task_type=payload.task_type,
        title=payload.title.strip(),
        equipment_kind=payload.equipment_kind,
        equipment_id=payload.equipment_id,
        equipment_name_snapshot=payload.equipment_name_snapshot,
        performed_at=performed_at,
        next_due_date=next_due,
        notes=payload.notes,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return MaintenanceLogResponse.model_validate(log)


@router.delete("/logs/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_log(
    log_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    log = db.scalar(
        select(MaintenanceLog).where(MaintenanceLog.id == log_id, MaintenanceLog.user_id == user.id)
    )
    if log is None:
        raise HTTPException(status_code=404, detail="Maintenance log not found.")
    db.delete(log)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
