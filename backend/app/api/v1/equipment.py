"""Equipment management endpoints: machines, grinders (with setting history), and accessories."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.uploads import commit_with_photo_cleanup
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.equipment import Accessory, Grinder, Machine
from app.models.extraction import Extraction
from app.models.upload import UploadedFile
from app.models.user import User
from app.schemas.common_time import as_utc
from app.schemas.equipment import (
    AccessoryCreate,
    AccessoryResponse,
    AccessoryUpdate,
    GrinderCreate,
    GrinderResponse,
    GrinderUpdate,
    MachineCreate,
    MachineResponse,
    MachineUpdate,
)

router = APIRouter(prefix="/equipment", tags=["equipment"])


def _verify_photo_owner(db: Session, user_id: str, photo_id: str | None) -> None:
    if not photo_id:
        return
    exists = db.scalar(
        select(UploadedFile.id).where(UploadedFile.id == photo_id, UploadedFile.user_id == user_id)
    )
    if exists is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found.")


def _clear_default_machines(db: Session, user_id: str, exclude_id: str | None = None) -> None:
    stmt = select(Machine).where(Machine.user_id == user_id, Machine.is_default.is_(True))
    if exclude_id:
        stmt = stmt.where(Machine.id != exclude_id)
    for row in db.scalars(stmt):
        row.is_default = False


def _clear_default_grinders(db: Session, user_id: str, exclude_id: str | None = None) -> None:
    stmt = select(Grinder).where(Grinder.user_id == user_id, Grinder.is_default.is_(True))
    if exclude_id:
        stmt = stmt.where(Grinder.id != exclude_id)
    for row in db.scalars(stmt):
        row.is_default = False


# --- Machines ---


@router.get("/machines", response_model=list[MachineResponse])
def list_machines(
    include_archived: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MachineResponse]:
    stmt = select(Machine).where(Machine.user_id == user.id)
    if not include_archived:
        stmt = stmt.where(Machine.is_archived.is_(False))
    stmt = stmt.order_by(Machine.is_default.desc(), Machine.created_at.desc())
    return [MachineResponse.model_validate(m) for m in db.scalars(stmt)]


@router.post("/machines", response_model=MachineResponse, status_code=status.HTTP_201_CREATED)
def create_machine(
    payload: MachineCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MachineResponse:
    _verify_photo_owner(db, user.id, payload.photo_id)
    if payload.is_default:
        _clear_default_machines(db, user.id)

    machine = Machine(
        user_id=user.id,
        **payload.model_dump(),
    )
    db.add(machine)
    db.flush()
    if machine.purchase_price and machine.purchase_price > 0:
        from app.services.budget import sync_equipment_expense

        sync_equipment_expense(
            db,
            user.id,
            kind="machine",
            equipment_id=machine.id,
            name=machine.display_label,
            price=machine.purchase_price,
            currency=machine.purchase_currency,
            purchase_date=machine.purchase_date,
            vendor=machine.brand,
            amortization_shots=machine.amortization_shots,
        )
    db.commit()
    db.refresh(machine)
    return MachineResponse.model_validate(machine)


@router.patch("/machines/{machine_id}", response_model=MachineResponse)
def update_machine(
    machine_id: str,
    payload: MachineUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MachineResponse:
    machine = db.scalar(select(Machine).where(Machine.id == machine_id, Machine.user_id == user.id))
    if machine is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "photo_id" in updates:
        _verify_photo_owner(db, user.id, updates["photo_id"])
    if updates.get("is_default") is True:
        _clear_default_machines(db, user.id, exclude_id=machine.id)

    for key, value in updates.items():
        setattr(machine, key, value)
    db.add(machine)
    from app.services.budget import sync_equipment_expense

    sync_equipment_expense(
        db,
        user.id,
        kind="machine",
        equipment_id=machine.id,
        name=machine.display_label,
        price=machine.purchase_price,
        currency=machine.purchase_currency,
        purchase_date=machine.purchase_date,
        vendor=machine.brand,
        amortization_shots=machine.amortization_shots,
    )
    db.commit()
    db.refresh(machine)
    return MachineResponse.model_validate(machine)


@router.delete("/machines/{machine_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_machine(
    machine_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    machine = db.scalar(select(Machine).where(Machine.id == machine_id, Machine.user_id == user.id))
    if machine is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found.")

    # Foreign key SET NULL preserves all historical extractions & their machine_name_snapshot
    db.delete(machine)
    commit_with_photo_cleanup(db, user.id, machine.photo_id, settings)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Grinders ---


@router.get("/grinders", response_model=list[GrinderResponse])
def list_grinders(
    include_archived: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[GrinderResponse]:
    stmt = select(Grinder).where(Grinder.user_id == user.id)
    if not include_archived:
        stmt = stmt.where(Grinder.is_archived.is_(False))
    stmt = stmt.order_by(Grinder.is_default.desc(), Grinder.created_at.desc())
    return [GrinderResponse.model_validate(g) for g in db.scalars(stmt)]


@router.post("/grinders", response_model=GrinderResponse, status_code=status.HTTP_201_CREATED)
def create_grinder(
    payload: GrinderCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GrinderResponse:
    _verify_photo_owner(db, user.id, payload.photo_id)
    if payload.is_default:
        _clear_default_grinders(db, user.id)

    grinder = Grinder(
        user_id=user.id,
        **payload.model_dump(),
    )
    db.add(grinder)
    db.flush()
    if grinder.purchase_price and grinder.purchase_price > 0:
        from app.services.budget import sync_equipment_expense

        sync_equipment_expense(
            db,
            user.id,
            kind="grinder",
            equipment_id=grinder.id,
            name=grinder.display_label,
            price=grinder.purchase_price,
            currency=grinder.purchase_currency,
            purchase_date=grinder.purchase_date,
            vendor=grinder.brand,
            amortization_shots=grinder.amortization_shots,
        )
    db.commit()
    db.refresh(grinder)
    return GrinderResponse.model_validate(grinder)


@router.patch("/grinders/{grinder_id}", response_model=GrinderResponse)
def update_grinder(
    grinder_id: str,
    payload: GrinderUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GrinderResponse:
    grinder = db.scalar(select(Grinder).where(Grinder.id == grinder_id, Grinder.user_id == user.id))
    if grinder is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grinder not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "photo_id" in updates:
        _verify_photo_owner(db, user.id, updates["photo_id"])
    if updates.get("is_default") is True:
        _clear_default_grinders(db, user.id, exclude_id=grinder.id)

    for key, value in updates.items():
        setattr(grinder, key, value)
    db.add(grinder)
    from app.services.budget import sync_equipment_expense

    sync_equipment_expense(
        db,
        user.id,
        kind="grinder",
        equipment_id=grinder.id,
        name=grinder.display_label,
        price=grinder.purchase_price,
        currency=grinder.purchase_currency,
        purchase_date=grinder.purchase_date,
        vendor=grinder.brand,
        amortization_shots=grinder.amortization_shots,
    )
    db.commit()
    db.refresh(grinder)
    return GrinderResponse.model_validate(grinder)


@router.delete("/grinders/{grinder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grinder(
    grinder_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    grinder = db.scalar(select(Grinder).where(Grinder.id == grinder_id, Grinder.user_id == user.id))
    if grinder is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grinder not found.")

    db.delete(grinder)
    commit_with_photo_cleanup(db, user.id, grinder.photo_id, settings)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/grinders/{grinder_id}/settings-history")
def get_grinder_settings_history(
    grinder_id: str,
    limit: int = Query(default=30, ge=1, le=200),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    grinder = db.scalar(select(Grinder).where(Grinder.id == grinder_id, Grinder.user_id == user.id))
    if grinder is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grinder not found.")

    rows = db.scalars(
        select(Extraction)
        .where(
            Extraction.user_id == user.id,
            Extraction.grinder_id == grinder_id,
            Extraction.grind_setting.is_not(None),
        )
        .order_by(Extraction.extracted_at.desc())
        .limit(limit)
    )
    return [
        {
            "extraction_id": r.id,
            "extracted_at": as_utc(r.extracted_at).isoformat(),
            "coffee_name": r.coffee_name_snapshot,
            "method": r.method,
            "grind_setting": r.grind_setting,
            "unit": r.grinder_unit_snapshot or grinder.adjustment_unit,
            "dose_g": r.dose_g,
            "yield_g": r.yield_g,
            "duration_s": r.duration_s,
        }
        for r in rows
    ]


# --- Accessories ---


@router.get("/accessories", response_model=list[AccessoryResponse])
def list_accessories(
    include_archived: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AccessoryResponse]:
    stmt = select(Accessory).where(Accessory.user_id == user.id)
    if not include_archived:
        stmt = stmt.where(Accessory.is_archived.is_(False))
    stmt = stmt.order_by(Accessory.category.asc(), Accessory.name.asc())
    return [AccessoryResponse.model_validate(a) for a in db.scalars(stmt)]


@router.post("/accessories", response_model=AccessoryResponse, status_code=status.HTTP_201_CREATED)
def create_accessory(
    payload: AccessoryCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AccessoryResponse:
    accessory = Accessory(user_id=user.id, **payload.model_dump())
    db.add(accessory)
    db.flush()
    if accessory.purchase_price and accessory.purchase_price > 0:
        from app.services.budget import sync_equipment_expense

        sync_equipment_expense(
            db,
            user.id,
            kind="accessory",
            equipment_id=accessory.id,
            name=accessory.name,
            price=accessory.purchase_price,
            currency=accessory.purchase_currency,
            purchase_date=accessory.purchase_date,
            vendor=accessory.brand,
            amortization_shots=accessory.amortization_shots,
        )
    db.commit()
    db.refresh(accessory)
    return AccessoryResponse.model_validate(accessory)


@router.patch("/accessories/{accessory_id}", response_model=AccessoryResponse)
def update_accessory(
    accessory_id: str,
    payload: AccessoryUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AccessoryResponse:
    accessory = db.scalar(
        select(Accessory).where(Accessory.id == accessory_id, Accessory.user_id == user.id)
    )
    if accessory is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Accessory not found.")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(accessory, key, value)
    db.add(accessory)
    from app.services.budget import sync_equipment_expense

    sync_equipment_expense(
        db,
        user.id,
        kind="accessory",
        equipment_id=accessory.id,
        name=accessory.name,
        price=accessory.purchase_price,
        currency=accessory.purchase_currency,
        purchase_date=accessory.purchase_date,
        vendor=accessory.brand,
        amortization_shots=accessory.amortization_shots,
    )
    db.commit()
    db.refresh(accessory)
    return AccessoryResponse.model_validate(accessory)


@router.delete("/accessories/{accessory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_accessory(
    accessory_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    accessory = db.scalar(
        select(Accessory).where(Accessory.id == accessory_id, Accessory.user_id == user.id)
    )
    if accessory is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Accessory not found.")

    db.delete(accessory)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
