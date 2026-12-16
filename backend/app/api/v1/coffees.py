"""Coffee library and bag/lot management endpoints."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.api.v1.uploads import commit_with_photo_cleanup
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.coffee import Coffee, CoffeeBag
from app.models.extraction import Extraction, TastingEvaluation
from app.models.upload import UploadedFile
from app.models.user import User
from app.schemas.coffee import (
    CoffeeBagCreate,
    CoffeeBagResponse,
    CoffeeBagUpdate,
    CoffeeCreate,
    CoffeeResponse,
    CoffeeUpdate,
)
from app.services.calculations import (
    compute_days_since_roast,
    compute_estimated_remaining_cost,
)

router = APIRouter(prefix="/coffees", tags=["coffees"])


def _verify_photo_owner(db: Session, user_id: str, photo_id: str | None) -> None:
    if not photo_id:
        return
    exists = db.scalar(
        select(UploadedFile.id).where(UploadedFile.id == photo_id, UploadedFile.user_id == user_id)
    )
    if exists is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found.")


def _serialize_bag(
    db: Session,
    bag: CoffeeBag,
    user_id: str,
    *,
    bag_ext_counts: dict[str, int] | None = None,
) -> CoffeeBagResponse:
    if bag_ext_counts is not None:
        ext_count = bag_ext_counts.get(bag.id, 0)
    else:
        ext_count = int(
            db.scalar(
                select(func.count())
                .select_from(Extraction)
                .where(Extraction.user_id == user_id, Extraction.coffee_bag_id == bag.id)
            )
            or 0
        )
    return CoffeeBagResponse(
        id=bag.id,
        coffee_id=bag.coffee_id,
        roast_date=bag.roast_date,
        purchase_date=bag.purchase_date,
        opened_date=bag.opened_date,
        finished_date=bag.finished_date,
        initial_weight_g=bag.initial_weight_g,
        remaining_weight_g=bag.remaining_weight_g,
        price=bag.price,
        currency=bag.currency,
        status=bag.status,
        lot_notes=bag.lot_notes,
        days_since_roast=compute_days_since_roast(bag.roast_date),
        estimated_remaining_cost=compute_estimated_remaining_cost(
            bag.remaining_weight_g, bag.price, bag.initial_weight_g
        ),
        extraction_count=ext_count,
        created_at=bag.created_at,
        updated_at=bag.updated_at,
    )


def _serialize_coffee(
    db: Session,
    coffee: Coffee,
    user_id: str,
    *,
    coffee_ext_counts: dict[str, int] | None = None,
    coffee_ratings: dict[str, tuple[float | None, float | None]] | None = None,
    bag_ext_counts: dict[str, int] | None = None,
) -> CoffeeResponse:
    if coffee_ext_counts is not None:
        ext_count = coffee_ext_counts.get(coffee.id, 0)
    else:
        ext_count = int(
            db.scalar(
                select(func.count())
                .select_from(Extraction)
                .where(Extraction.user_id == user_id, Extraction.coffee_id == coffee.id)
            )
            or 0
        )

    if coffee_ratings is not None:
        avg_rating_raw, best_rating_raw = coffee_ratings.get(coffee.id, (None, None))
    else:
        avg_rating_raw, best_rating_raw = db.execute(
            select(
                func.avg(TastingEvaluation.overall_rating),
                func.max(TastingEvaluation.overall_rating),
            )
            .join(Extraction, TastingEvaluation.extraction_id == Extraction.id)
            .where(
                Extraction.user_id == user_id,
                Extraction.coffee_id == coffee.id,
                TastingEvaluation.overall_rating.is_not(None),
            )
        ).one()

    serialized_bags = [
        _serialize_bag(db, b, user_id, bag_ext_counts=bag_ext_counts) for b in coffee.bags
    ]
    active_weights = [
        b.remaining_weight_g
        for b in coffee.bags
        if b.status != "finished" and b.remaining_weight_g is not None
    ]
    total_remaining = round(sum(active_weights), 1) if active_weights else None

    return CoffeeResponse(
        id=coffee.id,
        name=coffee.name,
        roaster=coffee.roaster,
        roaster_country=coffee.roaster_country,
        origin_country=coffee.origin_country,
        region=coffee.region,
        farm_or_producer=coffee.farm_or_producer,
        varietal=coffee.varietal,
        altitude=coffee.altitude,
        process=coffee.process,
        roast_level=coffee.roast_level,
        advertised_notes=coffee.advertised_notes,
        perceived_notes=coffee.perceived_notes,
        status=coffee.status,
        is_favorite=coffee.is_favorite,
        personal_rating=coffee.personal_rating,
        comments=coffee.comments,
        roaster_url=coffee.roaster_url,
        photo_id=coffee.photo_id,
        bags=serialized_bags,
        extraction_count=ext_count,
        avg_rating=round(float(avg_rating_raw), 1) if avg_rating_raw is not None else None,
        best_rating=round(float(best_rating_raw), 1) if best_rating_raw is not None else None,
        total_remaining_g=total_remaining,
        created_at=coffee.created_at,
        updated_at=coffee.updated_at,
    )


@router.get("", response_model=list[CoffeeResponse])
def list_coffees(
    search: str | None = Query(default=None, max_length=120),
    status_filter: str | None = Query(default=None, alias="status"),
    favorite_only: bool = Query(default=False),
    roast_level: str | None = Query(default=None),
    sort: str = Query(
        default="updated_desc", pattern="^(updated_desc|name_asc|rating_desc|created_desc)$"
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CoffeeResponse]:
    stmt = select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.user_id == user.id)

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Coffee.name.ilike(pattern),
                Coffee.roaster.ilike(pattern),
                Coffee.origin_country.ilike(pattern),
                Coffee.region.ilike(pattern),
                Coffee.varietal.ilike(pattern),
                Coffee.process.ilike(pattern),
            )
        )
    if status_filter:
        stmt = stmt.where(Coffee.status == status_filter)
    if favorite_only:
        stmt = stmt.where(Coffee.is_favorite.is_(True))
    if roast_level:
        stmt = stmt.where(Coffee.roast_level == roast_level)

    if sort == "name_asc":
        stmt = stmt.order_by(Coffee.name.asc())
    elif sort == "rating_desc":
        stmt = stmt.order_by(Coffee.personal_rating.desc().nullslast(), Coffee.updated_at.desc())
    elif sort == "created_desc":
        stmt = stmt.order_by(Coffee.created_at.desc())
    else:
        stmt = stmt.order_by(Coffee.updated_at.desc())

    coffees = list(db.scalars(stmt))
    if not coffees:
        return []

    coffee_ids = [c.id for c in coffees]
    bag_ids = [b.id for c in coffees for b in c.bags]

    coffee_ext_counts = {
        cid: int(cnt)
        for cid, cnt in db.execute(
            select(Extraction.coffee_id, func.count())
            .where(Extraction.user_id == user.id, Extraction.coffee_id.in_(coffee_ids))
            .group_by(Extraction.coffee_id)
        ).all()
        if cid is not None
    }
    coffee_ratings = {
        cid: (avg_r, max_r)
        for cid, avg_r, max_r in db.execute(
            select(
                Extraction.coffee_id,
                func.avg(TastingEvaluation.overall_rating),
                func.max(TastingEvaluation.overall_rating),
            )
            .join(Extraction, TastingEvaluation.extraction_id == Extraction.id)
            .where(
                Extraction.user_id == user.id,
                Extraction.coffee_id.in_(coffee_ids),
                TastingEvaluation.overall_rating.is_not(None),
            )
            .group_by(Extraction.coffee_id)
        ).all()
        if cid is not None
    }
    bag_ext_counts: dict[str, int] = {}
    if bag_ids:
        bag_ext_counts = {
            bid: int(cnt)
            for bid, cnt in db.execute(
                select(Extraction.coffee_bag_id, func.count())
                .where(Extraction.user_id == user.id, Extraction.coffee_bag_id.in_(bag_ids))
                .group_by(Extraction.coffee_bag_id)
            ).all()
            if bid is not None
        }

    return [
        _serialize_coffee(
            db,
            c,
            user.id,
            coffee_ext_counts=coffee_ext_counts,
            coffee_ratings=coffee_ratings,
            bag_ext_counts=bag_ext_counts,
        )
        for c in coffees
    ]


@router.post("", response_model=CoffeeResponse, status_code=status.HTTP_201_CREATED)
def create_coffee(
    payload: CoffeeCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CoffeeResponse:
    _verify_photo_owner(db, user.id, payload.photo_id)
    coffee_data = payload.model_dump(exclude={"initial_bag"})
    coffee = Coffee(user_id=user.id, **coffee_data)
    db.add(coffee)
    db.flush()

    if payload.initial_bag is not None:
        bag_data = payload.initial_bag.model_dump()
        if (
            bag_data.get("remaining_weight_g") is None
            and bag_data.get("initial_weight_g") is not None
        ):
            bag_data["remaining_weight_g"] = bag_data["initial_weight_g"]
        if bag_data.get("status") == "active" and bag_data.get("opened_date") is None:
            bag_data["opened_date"] = date.today()
        new_bag = CoffeeBag(user_id=user.id, coffee_id=coffee.id, **bag_data)
        db.add(new_bag)
        db.flush()
        if new_bag.price and new_bag.price > 0:
            from app.services.budget import sync_bag_expense

            sync_bag_expense(db, user.id, coffee, new_bag)

    db.commit()
    coffee = db.scalar(
        select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.id == coffee.id)
    )  # type: ignore[assignment]
    return _serialize_coffee(db, coffee, user.id)


@router.get("/{coffee_id}", response_model=CoffeeResponse)
def get_coffee(
    coffee_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CoffeeResponse:
    coffee = db.scalar(
        select(Coffee)
        .options(selectinload(Coffee.bags))
        .where(Coffee.id == coffee_id, Coffee.user_id == user.id)
    )
    if coffee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee not found.")
    return _serialize_coffee(db, coffee, user.id)


@router.patch("/{coffee_id}", response_model=CoffeeResponse)
def update_coffee(
    coffee_id: str,
    payload: CoffeeUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CoffeeResponse:
    coffee = db.scalar(
        select(Coffee)
        .options(selectinload(Coffee.bags))
        .where(Coffee.id == coffee_id, Coffee.user_id == user.id)
    )
    if coffee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "photo_id" in updates:
        _verify_photo_owner(db, user.id, updates["photo_id"])

    for key, value in updates.items():
        setattr(coffee, key, value)
    db.add(coffee)
    db.commit()
    db.refresh(coffee)
    return _serialize_coffee(db, coffee, user.id)


@router.delete("/{coffee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_coffee(
    coffee_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    coffee = db.scalar(select(Coffee).where(Coffee.id == coffee_id, Coffee.user_id == user.id))
    if coffee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee not found.")

    # Foreign key SET NULL on extractions preserves historical shots & coffee_name_snapshot
    db.delete(coffee)
    commit_with_photo_cleanup(db, user.id, coffee.photo_id, settings)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Coffee Bags / Lots ---


@router.post(
    "/{coffee_id}/bags", response_model=CoffeeBagResponse, status_code=status.HTTP_201_CREATED
)
def create_coffee_bag(
    coffee_id: str,
    payload: CoffeeBagCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CoffeeBagResponse:
    coffee = db.scalar(select(Coffee).where(Coffee.id == coffee_id, Coffee.user_id == user.id))
    if coffee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee not found.")

    bag_data = payload.model_dump()
    if bag_data.get("remaining_weight_g") is None and bag_data.get("initial_weight_g") is not None:
        bag_data["remaining_weight_g"] = bag_data["initial_weight_g"]
    if bag_data.get("status") == "active" and bag_data.get("opened_date") is None:
        bag_data["opened_date"] = date.today()

    bag = CoffeeBag(user_id=user.id, coffee_id=coffee.id, **bag_data)
    db.add(bag)
    db.flush()

    if bag.price and bag.price > 0:
        from app.services.budget import sync_bag_expense

        sync_bag_expense(db, user.id, coffee, bag)

    # If user repurchases a previously finished coffee, automatically return it to active/in_stock
    if coffee.status in ("finished", "wishlist"):
        coffee.status = "active" if bag.status == "active" else "in_stock"
        db.add(coffee)

    db.commit()
    db.refresh(bag)
    return _serialize_bag(db, bag, user.id)


@router.patch("/bags/{bag_id}", response_model=CoffeeBagResponse)
def update_coffee_bag(
    bag_id: str,
    payload: CoffeeBagUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CoffeeBagResponse:
    bag = db.scalar(select(CoffeeBag).where(CoffeeBag.id == bag_id, CoffeeBag.user_id == user.id))
    if bag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee bag not found.")

    updates = payload.model_dump(exclude_unset=True)
    if (
        updates.get("status") == "active"
        and bag.opened_date is None
        and "opened_date" not in updates
    ):
        updates["opened_date"] = date.today()
    if (
        updates.get("status") == "finished"
        and bag.finished_date is None
        and "finished_date" not in updates
    ):
        updates["finished_date"] = date.today()

    for key, value in updates.items():
        setattr(bag, key, value)
    db.add(bag)
    coffee = db.scalar(
        select(Coffee).where(Coffee.id == bag.coffee_id, Coffee.user_id == user.id)
    )
    if coffee is not None:
        from app.services.budget import recompute_bag_extraction_costs, sync_bag_expense

        sync_bag_expense(db, user.id, coffee, bag)
        if any(k in updates for k in ("price", "initial_weight_g", "currency")):
            recompute_bag_extraction_costs(db, user.id, bag)
    db.commit()
    db.refresh(bag)
    return _serialize_bag(db, bag, user.id)


@router.delete("/bags/{bag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_coffee_bag(
    bag_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    bag = db.scalar(select(CoffeeBag).where(CoffeeBag.id == bag_id, CoffeeBag.user_id == user.id))
    if bag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee bag not found.")

    db.delete(bag)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
