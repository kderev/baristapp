"""Recipes book API endpoints: built-in starter library + personal CRUD, duplicate, and extraction conversion."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.coffee import Coffee
from app.models.equipment import Grinder, Machine
from app.models.extraction import Extraction
from app.models.progression import Recipe
from app.models.user import User, UserProfile
from app.schemas.progression import RecipeCreate, RecipeResponse, RecipeUpdate
from app.services.recipes_catalog import get_builtin_recipes

router = APIRouter(prefix="/recipes", tags=["recipes"])


def _verify_recipe_refs(
    db: Session,
    user_id: str,
    coffee_id: str | None,
    machine_id: str | None,
    grinder_id: str | None,
) -> None:
    if coffee_id and db.scalar(
        select(Coffee.id).where(Coffee.id == coffee_id, Coffee.user_id == user_id)
    ) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coffee not found.")
    if machine_id and db.scalar(
        select(Machine.id).where(Machine.id == machine_id, Machine.user_id == user_id)
    ) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Machine not found.")
    if grinder_id and db.scalar(
        select(Grinder.id).where(Grinder.id == grinder_id, Grinder.user_id == user_id)
    ) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grinder not found.")


@router.get("", response_model=list[RecipeResponse])
def list_recipes(
    category: str | None = Query(default=None),
    include_builtin: bool = Query(default=True),
    favorite_only: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[RecipeResponse]:
    stmt = select(Recipe).where(Recipe.user_id == user.id)
    if category:
        stmt = stmt.where(Recipe.category == category)
    if favorite_only:
        stmt = stmt.where(Recipe.is_favorite.is_(True))
    stmt = stmt.order_by(Recipe.is_favorite.desc(), Recipe.updated_at.desc())

    personal = [RecipeResponse.model_validate(r) for r in db.scalars(stmt)]

    if not include_builtin or favorite_only:
        return personal

    profile = db.get(UserProfile, user.id)
    locale = profile.locale if profile else "fr"
    builtins = get_builtin_recipes(locale)
    if category:
        builtins = [b for b in builtins if b["category"] == category]
    return personal + [RecipeResponse.model_validate(b) for b in builtins]


@router.post("", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(
    payload: RecipeCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecipeResponse:
    _verify_recipe_refs(db, user.id, payload.coffee_id, payload.machine_id, payload.grinder_id)
    recipe = Recipe(
        user_id=user.id,
        title=payload.title.strip(),
        category=payload.category,
        difficulty=payload.difficulty,
        description=payload.description,
        ingredients=[i.model_dump() for i in payload.ingredients],
        steps=[s.model_dump() for s in payload.steps],
        equipment_needed=payload.equipment_needed,
        recommended_params=payload.recommended_params,
        tips=payload.tips,
        alternatives=payload.alternatives,
        is_favorite=payload.is_favorite,
        coffee_id=payload.coffee_id,
        machine_id=payload.machine_id,
        grinder_id=payload.grinder_id,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return RecipeResponse.model_validate(recipe)


@router.post("/from-extraction/{extraction_id}", response_model=RecipeResponse, status_code=201)
def create_recipe_from_extraction(
    extraction_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecipeResponse:
    ext = db.scalar(
        select(Extraction).where(Extraction.id == extraction_id, Extraction.user_id == user.id)
    )
    if ext is None:
        raise HTTPException(status_code=404, detail="Extraction not found.")

    coffee_label = ext.coffee_name_snapshot or ext.method
    ingredients = []
    if ext.dose_g:
        ingredients.append({"name": coffee_label, "amount": f"{ext.dose_g:g} g"})
    if ext.yield_g:
        ingredients.append({"name": "Boisson en tasse / Yield", "amount": f"{ext.yield_g:g} g"})

    steps = [
        {
            "title": "Préparation / Prep",
            "instruction": f"Dose {ext.dose_g or '—'} g"
            + (
                f", mouture {ext.grind_setting} {ext.grinder_unit_snapshot or ''}".strip()
                if ext.grind_setting
                else ""
            ),
            "duration_s": None,
        },
        {
            "title": "Extraction",
            "instruction": f"Viser {ext.yield_g or '—'} g en tasse ({ext.method}).",
            "duration_s": int(round(ext.duration_s)) if ext.duration_s else None,
        },
    ]

    equipment = [x for x in (ext.machine_name_snapshot, ext.grinder_name_snapshot) if x]
    recipe = Recipe(
        user_id=user.id,
        title=f"{coffee_label} ({ext.method})",
        category=ext.method,
        difficulty="intermediate",
        description=ext.notes,
        ingredients=ingredients,
        steps=steps,
        equipment_needed=equipment,
        recommended_params={
            "dose_g": ext.dose_g,
            "yield_g": ext.yield_g,
            "duration_s": ext.duration_s,
            "brew_ratio": ext.brew_ratio,
            "grind_setting": ext.grind_setting,
            "grinder": ext.grinder_name_snapshot,
            "temperature": ext.temperature_label,
        },
        coffee_id=ext.coffee_id,
        machine_id=ext.machine_id,
        grinder_id=ext.grinder_id,
        source_extraction_id=ext.id,
        is_favorite=True,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return RecipeResponse.model_validate(recipe)


@router.patch("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: str,
    payload: RecipeUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecipeResponse:
    recipe = db.scalar(select(Recipe).where(Recipe.id == recipe_id, Recipe.user_id == user.id))
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found.")

    updates = payload.model_dump(exclude_unset=True)
    _verify_recipe_refs(
        db,
        user.id,
        updates.get("coffee_id"),
        updates.get("machine_id"),
        updates.get("grinder_id"),
    )
    if "ingredients" in updates and updates["ingredients"] is not None:
        updates["ingredients"] = [
            i.model_dump() if hasattr(i, "model_dump") else i for i in updates["ingredients"]
        ]
    if "steps" in updates and updates["steps"] is not None:
        updates["steps"] = [
            s.model_dump() if hasattr(s, "model_dump") else s for s in updates["steps"]
        ]
    for k, v in updates.items():
        setattr(recipe, k, v)
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return RecipeResponse.model_validate(recipe)


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    recipe = db.scalar(select(Recipe).where(Recipe.id == recipe_id, Recipe.user_id == user.id))
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    db.delete(recipe)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
