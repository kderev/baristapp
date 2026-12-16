"""Data portability endpoints: CSV/JSON exports and validated non-destructive deduplicated import."""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.api.v1.extractions import _apply_accessories, _recompute_metrics, _upsert_tasting
from app.core.database import get_db
from app.models.coffee import Coffee, CoffeeBag
from app.models.equipment import Accessory, Grinder, Machine
from app.models.extraction import Extraction, TastingEvaluation
from app.models.progression import MaintenanceLog, Recipe
from app.models.user import User, UserProfile
from app.schemas.coffee import CoffeeBagCreate
from app.schemas.equipment import AccessoryCreate, GrinderCreate, MachineCreate
from app.schemas.extraction import TastingEvaluationInput, TastingEvaluationResponse
from app.services.budget import sync_bag_expense, sync_equipment_expense

router = APIRouter(prefix="/data", tags=["data-portability"])

_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _csv_safe(value: Any) -> Any:
    """Prevent CSV formula injection when opened in Excel or LibreOffice."""
    if isinstance(value, str) and value and value[0] in _CSV_FORMULA_PREFIXES:
        return f"'{value}"
    return value


@router.get("/export/extractions.csv")
def export_extractions_csv(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    rows = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
            .where(Extraction.user_id == user.id)
            .order_by(Extraction.extracted_at.desc())
        )
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "id",
            "extracted_at",
            "coffee",
            "machine",
            "grinder",
            "grind_setting",
            "grinder_unit",
            "method",
            "dose_g",
            "yield_g",
            "duration_s",
            "timer_convention",
            "brew_ratio",
            "avg_flow_rate_g_s",
            "estimated_cost",
            "overall_rating",
            "acidity_quality",
            "bitterness_quality",
            "mouthfeel",
            "aromas",
            "notes",
        ]
    )
    for e in rows:
        t = e.tasting
        aromas = "; ".join(f"{a.descriptor}({a.intensity})" for a in t.aromas) if t else ""
        writer.writerow(
            [
                _csv_safe(v)
                for v in (
                    e.id,
                    e.extracted_at.isoformat(),
                    e.coffee_name_snapshot or "",
                    e.machine_name_snapshot or "",
                    e.grinder_name_snapshot or "",
                    e.grind_setting or "",
                    e.grinder_unit_snapshot or "",
                    e.method,
                    e.dose_g if e.dose_g is not None else "",
                    e.yield_g if e.yield_g is not None else "",
                    e.duration_s if e.duration_s is not None else "",
                    e.timer_convention,
                    e.brew_ratio if e.brew_ratio is not None else "",
                    e.avg_flow_rate_g_s if e.avg_flow_rate_g_s is not None else "",
                    e.estimated_cost if e.estimated_cost is not None else "",
                    t.overall_rating if t and t.overall_rating is not None else "",
                    t.acidity_quality or "" if t else "",
                    t.bitterness_quality or "" if t else "",
                    t.mouthfeel or "" if t else "",
                    aromas,
                    e.notes or "",
                )
            ]
        )
    return Response(
        content=buf.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="baristapp-extractions.csv"'},
    )


@router.get("/export/coffees.csv")
def export_coffees_csv(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    rows = list(
        db.scalars(
            select(Coffee)
            .options(selectinload(Coffee.bags))
            .where(Coffee.user_id == user.id)
            .order_by(Coffee.name.asc())
        )
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "id",
            "name",
            "roaster",
            "origin_country",
            "region",
            "varietal",
            "process",
            "roast_level",
            "status",
            "is_favorite",
            "advertised_notes",
            "bags_count",
            "comments",
        ]
    )
    for c in rows:
        writer.writerow(
            [
                _csv_safe(v)
                for v in (
                    c.id,
                    c.name,
                    c.roaster or "",
                    c.origin_country or "",
                    c.region or "",
                    c.varietal or "",
                    c.process or "",
                    c.roast_level or "",
                    c.status,
                    c.is_favorite,
                    "; ".join(c.advertised_notes or []),
                    len(c.bags),
                    c.comments or "",
                )
            ]
        )
    return Response(
        content=buf.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="baristapp-coffees.csv"'},
    )


@router.get("/export/recipes.json")
def export_recipes_json(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = list(db.scalars(select(Recipe).where(Recipe.user_id == user.id)))
    return {
        "format": "baristapp-recipes-v1",
        "exported_at": datetime.now(UTC).isoformat(),
        "recipes": [
            {
                "title": r.title,
                "category": r.category,
                "difficulty": r.difficulty,
                "description": r.description,
                "ingredients": r.ingredients,
                "steps": r.steps,
                "equipment_needed": r.equipment_needed,
                "recommended_params": r.recommended_params,
                "tips": r.tips,
                "alternatives": r.alternatives,
            }
            for r in rows
        ],
    }


@router.get("/export/full.json")
def export_full_personal_data(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Full personal data export (never includes password hashes or encrypted API keys)."""
    profile = db.get(UserProfile, user.id)
    machines = list(db.scalars(select(Machine).where(Machine.user_id == user.id)))
    grinders = list(db.scalars(select(Grinder).where(Grinder.user_id == user.id)))
    accessories = list(db.scalars(select(Accessory).where(Accessory.user_id == user.id)))
    coffees = list(
        db.scalars(
            select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.user_id == user.id)
        )
    )
    extractions = list(
        db.scalars(
            select(Extraction)
            .options(selectinload(Extraction.accessory_links))
            .options(selectinload(Extraction.tasting).selectinload(TastingEvaluation.aromas))
            .where(Extraction.user_id == user.id)
        )
    )
    recipes = list(db.scalars(select(Recipe).where(Recipe.user_id == user.id)))
    maint_logs = list(db.scalars(select(MaintenanceLog).where(MaintenanceLog.user_id == user.id)))

    return {
        "format": "baristapp-export-v1",
        "exported_at": datetime.now(UTC).isoformat(),
        "profile": {
            "display_name": profile.display_name if profile else None,
            "experience_level": profile.experience_level if profile else "beginner",
            "aroma_preferences": profile.aroma_preferences if profile else [],
            "preferred_roast_levels": profile.preferred_roast_levels if profile else [],
            "locale": profile.locale if profile else "fr",
        },
        "machines": [
            {
                "id": m.id,
                "purchase_price": m.purchase_price,
                "purchase_currency": m.purchase_currency,
                "purchase_date": m.purchase_date,
                "amortization_shots": m.amortization_shots,
                "brand": m.brand,
                "model": m.model,
                "machine_type": m.machine_type,
                "portafilter_diameter_mm": m.portafilter_diameter_mm,
            }
            for m in machines
        ],
        "grinders": [
            {
                "id": g.id,
                "purchase_price": g.purchase_price,
                "purchase_currency": g.purchase_currency,
                "purchase_date": g.purchase_date,
                "amortization_shots": g.amortization_shots,
                "brand": g.brand,
                "model": g.model,
                "grinder_type": g.grinder_type,
                "adjustment_unit": g.adjustment_unit,
            }
            for g in grinders
        ],
        "accessories": [
            {
                "id": a.id,
                "purchase_price": a.purchase_price,
                "purchase_currency": a.purchase_currency,
                "purchase_date": a.purchase_date,
                "amortization_shots": a.amortization_shots,
                "name": a.name,
                "category": a.category,
            }
            for a in accessories
        ],
        "coffees": [
            {
                "id": c.id,
                "personal_rating": c.personal_rating,
                "name": c.name,
                "roaster": c.roaster,
                "origin_country": c.origin_country,
                "region": c.region,
                "varietal": c.varietal,
                "process": c.process,
                "roast_level": c.roast_level,
                "advertised_notes": c.advertised_notes,
                "status": c.status,
                "bags": [
                    {
                        "id": b.id,
                        "purchase_date": b.purchase_date,
                        "opened_date": b.opened_date,
                        "lot_notes": b.lot_notes,
                        "roast_date": b.roast_date.isoformat() if b.roast_date else None,
                        "initial_weight_g": b.initial_weight_g,
                        "remaining_weight_g": b.remaining_weight_g,
                        "price": b.price,
                        "currency": b.currency,
                        "status": b.status,
                    }
                    for b in c.bags
                ],
            }
            for c in coffees
        ],
        "extractions": [
            {
                "accessory_ids": [
                    link.accessory_id for link in e.accessory_links if link.accessory_id
                ],
                "coffee_id": e.coffee_id,
                "coffee_bag_id": e.coffee_bag_id,
                "machine_id": e.machine_id,
                "grinder_id": e.grinder_id,
                "drink_type": e.drink_type,
                "extra_ingredients_cost": e.extra_ingredients_cost,
                "consumables_cost": e.consumables_cost,
                "tasting": TastingEvaluationResponse.model_validate(e.tasting).model_dump()
                if e.tasting
                else None,
                "extracted_at": e.extracted_at.isoformat(),
                "coffee_name": e.coffee_name_snapshot,
                "machine_name": e.machine_name_snapshot,
                "grinder_name": e.grinder_name_snapshot,
                "grind_setting": e.grind_setting,
                "method": e.method,
                "dose_g": e.dose_g,
                "yield_g": e.yield_g,
                "duration_s": e.duration_s,
                "notes": e.notes,
                "overall_rating": e.tasting.overall_rating if e.tasting else None,
            }
            for e in extractions
        ],
        "recipes": [
            {
                "title": r.title,
                "category": r.category,
                "ingredients": r.ingredients,
                "steps": r.steps,
            }
            for r in recipes
        ],
        "maintenance_logs": [
            {
                "title": log.title,
                "task_type": log.task_type,
                "performed_at": log.performed_at.isoformat(),
            }
            for log in maint_logs
        ],
    }


class ImportPayload(BaseModel):
    format: str
    confirm_merge: bool = False
    machines: list[dict[str, Any]] = Field(default_factory=list, max_length=1000)
    grinders: list[dict[str, Any]] = Field(default_factory=list, max_length=1000)
    accessories: list[dict[str, Any]] = Field(default_factory=list, max_length=1000)
    coffees: list[dict[str, Any]] = Field(default_factory=list, max_length=2000)
    extractions: list[dict[str, Any]] = Field(default_factory=list, max_length=10000)
    recipes: list[dict[str, Any]] = Field(default_factory=list, max_length=1000)


def _safe_float(raw: Any, *, min_val: float = 0.0, max_val: float = 100000.0) -> float | None:
    if raw is None or raw == "":
        return None
    if isinstance(raw, bool):
        return None
    try:
        val = float(raw)
    except (ValueError, TypeError):
        return None
    import math

    if not math.isfinite(val) or val < min_val or val > max_val:
        return None
    return val


def _safe_str(raw: Any, max_len: int) -> str | None:
    if raw is None:
        return None
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip()
    return cleaned[:max_len] if cleaned else None


def _restore_equipment(db, user_id, items, model, schema, kind):
    def label(row):
        return (row.name if kind == "accessory" else row.display_label).strip().casefold()

    existing = {
        label(row): row for row in db.scalars(select(model).where(model.user_id == user_id))
    }
    refs = {}
    fields = {
        "brand",
        "model",
        "name",
        "category",
        "machine_type",
        "grinder_type",
        "portafilter_diameter_mm",
        "adjustment_unit",
        "purchase_price",
        "purchase_currency",
        "purchase_date",
        "amortization_shots",
    }
    for item in items:
        try:
            values = schema.model_validate({k: v for k, v in item.items() if k in fields})
        except ValidationError:
            continue
        row = model(user_id=user_id, **values.model_dump())
        key = label(row)
        if key not in existing:
            db.add(row)
            db.flush()
            existing[key] = row
            if row.purchase_price:
                sync_equipment_expense(
                    db,
                    user_id,
                    kind=kind,
                    equipment_id=row.id,
                    name=row.name if kind == "accessory" else row.display_label,
                    price=row.purchase_price,
                    currency=row.purchase_currency,
                    purchase_date=row.purchase_date,
                    amortization_shots=row.amortization_shots,
                )
        if source := _safe_str(item.get("id"), 128):
            refs[source] = existing[key]
    return refs, existing


@router.post("/import/full")
def import_personal_data(
    payload: ImportPayload,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Validated, deduplicated, non-destructive import of BaristApp JSON exports."""
    if payload.format not in ("baristapp-export-v1", "baristapp-recipes-v1"):
        raise HTTPException(status_code=400, detail="Unsupported BaristApp import format.")
    if not payload.confirm_merge:
        raise HTTPException(
            status_code=400,
            detail="Explicit confirmation (confirm_merge=true) is required to import data.",
        )

    valid_roasts = {"light", "light_medium", "medium", "medium_dark", "dark"}
    valid_methods = {
        "espresso",
        "ristretto",
        "lungo",
        "americano",
        "v60",
        "aeropress",
        "chemex",
        "french_press",
        "moka",
        "cold_brew",
        "other",
    }

    machines, machine_names = _restore_equipment(
        db, user.id, payload.machines, Machine, MachineCreate, "machine"
    )
    grinders, grinder_names = _restore_equipment(
        db, user.id, payload.grinders, Grinder, GrinderCreate, "grinder"
    )
    accessories, _ = _restore_equipment(
        db, user.id, payload.accessories, Accessory, AccessoryCreate, "accessory"
    )
    existing_coffees = {
        (c.name.strip().lower(), (c.roaster or "").strip().lower()): c
        for c in db.scalars(
            select(Coffee).options(selectinload(Coffee.bags)).where(Coffee.user_id == user.id)
        )
    }
    coffee_refs = {c.id: c for c in existing_coffees.values()}
    bag_refs = {bag.id: bag for c in existing_coffees.values() for bag in c.bags}
    imported_coffees = 0
    skipped_coffees = 0

    for item in payload.coffees:
        name = _safe_str(item.get("name"), 200)
        if not name:
            continue
        roaster = _safe_str(item.get("roaster"), 160)
        key = (name.lower(), (roaster or "").lower())
        if key in existing_coffees:
            skipped_coffees += 1
            coffee = existing_coffees[key]
        else:
            raw_roast = item.get("roast_level")
            raw_notes = item.get("advertised_notes")
            notes_list = (
                [str(n).strip()[:80] for n in raw_notes if isinstance(n, str) and n.strip()][:30]
                if isinstance(raw_notes, list)
                else []
            )
            coffee = Coffee(
                user_id=user.id,
                name=name,
                personal_rating=_safe_float(item.get("personal_rating"), max_val=10),
                roaster=roaster,
                origin_country=_safe_str(item.get("origin_country"), 120),
                region=_safe_str(item.get("region"), 160),
                varietal=_safe_str(item.get("varietal"), 160),
                process=_safe_str(item.get("process"), 120),
                roast_level=raw_roast
                if isinstance(raw_roast, str) and raw_roast in valid_roasts
                else None,
                advertised_notes=notes_list,
                status=item.get("status")
                if item.get("status") in ("in_stock", "active", "finished", "wishlist")
                else "in_stock",
            )
            db.add(coffee)
            db.flush()
            existing_coffees[key] = coffee
            imported_coffees += 1

        if source := _safe_str(item.get("id"), 128):
            coffee_refs[source] = coffee
        bags = item.get("bags")
        if not isinstance(bags, list):
            continue
        # Match each existing lot at most once, even for two identical purchases.
        available = list(coffee.bags)
        for raw in bags[:1000]:
            try:
                values = CoffeeBagCreate.model_validate(raw)
            except ValidationError:
                continue
            bag = next(
                (
                    b
                    for b in available
                    if all(
                        getattr(b, k) == getattr(values, k)
                        for k in (
                            "roast_date",
                            "purchase_date",
                            "initial_weight_g",
                            "price",
                            "currency",
                        )
                    )
                ),
                None,
            )
            if bag:
                available.remove(bag)
            else:
                bag = CoffeeBag(user_id=user.id, coffee_id=coffee.id, **values.model_dump())
                coffee.bags.append(bag)
                db.add(bag)
                db.flush()
                if bag.price:
                    sync_bag_expense(db, user.id, coffee, bag)
            if source := _safe_str(raw.get("id"), 128):
                bag_refs[source] = bag

    coffee_names = {}
    for coffee in existing_coffees.values():
        key = coffee.name.casefold()
        coffee_names[key] = coffee if key not in coffee_names else None

    existing_ext_sigs = {
        (
            e.extracted_at.strftime("%Y-%m-%dT%H:%M:%S.%f"),
            e.coffee_name_snapshot or "",
            e.dose_g,
            e.yield_g,
        )
        for e in db.scalars(select(Extraction).where(Extraction.user_id == user.id))
    }
    imported_extractions = 0
    skipped_extractions = 0

    for item in payload.extractions:
        raw_dt = item.get("extracted_at")
        try:
            dt = datetime.fromisoformat(str(raw_dt)) if raw_dt else datetime.now(UTC)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=UTC)
        except ValueError:
            dt = datetime.now(UTC)
        c_name = _safe_str(item.get("coffee_name"), 240)
        dose = _safe_float(item.get("dose_g"), min_val=0.0, max_val=500.0)
        yld = _safe_float(item.get("yield_g"), min_val=0.0, max_val=5000.0)
        dur = _safe_float(item.get("duration_s"), min_val=0.0, max_val=86400.0)
        raw_method = item.get("method")
        method = (
            raw_method
            if isinstance(raw_method, str) and raw_method in valid_methods
            else "espresso"
        )
        sig = (dt.strftime("%Y-%m-%dT%H:%M:%S.%f"), c_name or "", dose, yld)
        if sig in existing_ext_sigs:
            skipped_extractions += 1
            continue
        coffee = coffee_refs.get(_safe_str(item.get("coffee_id"), 128)) or coffee_names.get(
            (c_name or "").casefold()
        )
        bag = bag_refs.get(_safe_str(item.get("coffee_bag_id"), 128))
        if not coffee or (bag and bag.coffee_id != coffee.id):
            bag = None
        machine = machines.get(_safe_str(item.get("machine_id"), 128)) or machine_names.get(
            (_safe_str(item.get("machine_name"), 240) or "").casefold()
        )
        grinder = grinders.get(_safe_str(item.get("grinder_id"), 128)) or grinder_names.get(
            (_safe_str(item.get("grinder_name"), 240) or "").casefold()
        )
        ext = Extraction(
            coffee_id=coffee.id if coffee else None,
            coffee_bag_id=bag.id if bag else None,
            machine_id=machine.id if machine else None,
            grinder_id=grinder.id if grinder else None,
            grinder_unit_snapshot=grinder.adjustment_unit if grinder else None,
            drink_type=_safe_str(item.get("drink_type"), 48),
            extra_ingredients_cost=_safe_float(item.get("extra_ingredients_cost")),
            consumables_cost=_safe_float(item.get("consumables_cost")),
            user_id=user.id,
            extracted_at=dt,
            coffee_name_snapshot=c_name,
            machine_name_snapshot=_safe_str(item.get("machine_name"), 240),
            grinder_name_snapshot=_safe_str(item.get("grinder_name"), 240),
            grind_setting=_safe_str(item.get("grind_setting"), 64),
            method=method,
            dose_g=dose,
            yield_g=yld,
            duration_s=dur,
            notes=_safe_str(item.get("notes"), 4000),
        )
        _recompute_metrics(ext, bag, machine=machine, grinder=grinder, db=db)
        db.add(ext)
        accessory_ids = item.get("accessory_ids")
        if isinstance(accessory_ids, list) and accessory_ids:
            mapped = [
                accessories[key].id
                for key in accessory_ids[:30]
                if isinstance(key, str) and key in accessories
            ]
            db.flush()
            _apply_accessories(db, ext, user.id, mapped)
        rating = _safe_float(item.get("overall_rating"), max_val=10)
        try:
            tasting = TastingEvaluationInput.model_validate(
                item.get("tasting") or {**item, "overall_rating": rating}
            )
        except ValidationError:
            tasting = TastingEvaluationInput(overall_rating=rating)
        if tasting.model_dump(exclude_none=True, exclude_defaults=True):
            db.flush()
            _upsert_tasting(db, ext, tasting)
        existing_ext_sigs.add(sig)
        imported_extractions += 1

    existing_recipes = {
        r.title.strip().lower() for r in db.scalars(select(Recipe).where(Recipe.user_id == user.id))
    }
    imported_recipes = 0
    for item in payload.recipes:
        title = _safe_str(item.get("title"), 200)
        if not title or title.lower() in existing_recipes:
            continue
        category = _safe_str(item.get("category"), 48) or "espresso"
        db.add(
            Recipe(
                user_id=user.id,
                title=title,
                category=category,
                ingredients=item.get("ingredients")
                if isinstance(item.get("ingredients"), list)
                else [],
                steps=item.get("steps") if isinstance(item.get("steps"), list) else [],
            )
        )
        existing_recipes.add(title.lower())
        imported_recipes += 1

    db.commit()
    return {
        "imported_coffees": imported_coffees,
        "skipped_coffees": skipped_coffees,
        "imported_extractions": imported_extractions,
        "skipped_extractions": skipped_extractions,
        "imported_recipes": imported_recipes,
    }
