"""Coffee Passport REST endpoints: world map overview, country details, recommendations, wishlist."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.coffee import Coffee
from app.models.user import User, UserProfile
from app.services.passport import (
    build_passport_overview,
    build_passport_recommendations,
    get_passport_country_detail,
)
from app.services.passport_atlas import ATLAS_BY_CODE

router = APIRouter(prefix="/passport", tags=["passport"])


@router.get("/overview")
def get_passport_overview(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    return build_passport_overview(db, user.id, locale=locale)


@router.get("/countries/{code}")
def get_passport_country(
    code: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    detail = get_passport_country_detail(db, user.id, code, locale=locale)
    if detail is None:
        raise HTTPException(status_code=404, detail="Producing country not found in atlas.")
    return detail


@router.get("/recommendations")
def get_passport_recommendations(
    use_ai: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    return build_passport_recommendations(
        db, user.id, locale=locale, use_ai=use_ai, settings=settings
    )


@router.post("/countries/{code}/wishlist", status_code=201)
def add_passport_country_to_wishlist(
    code: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    upper = code.strip().upper()
    atlas = ATLAS_BY_CODE.get(upper)
    if atlas is None:
        raise HTTPException(status_code=404, detail="Producing country not found in atlas.")

    profile = db.get(UserProfile, user.id)
    is_fr = not (profile and profile.locale == "en")
    lang = "fr" if is_fr else "en"
    content = atlas[lang]

    coffee = Coffee(
        user_id=user.id,
        name=f"{content['name']} — {content['regions'][0]}" if content["regions"] else content["name"],
        origin_country=content["name"],
        region=content["regions"][0] if content["regions"] else None,
        varietal=content["varietals"][0] if content["varietals"] else None,
        process=content["processes"][0] if content["processes"] else None,
        status="wishlist",
        comments=(
            "Ajouté depuis Coffee Passport (origine à découvrir chez un torréfacteur de votre choix)."
            if is_fr
            else "Added from Coffee Passport (origin to explore at a roaster of your choice)."
        ),
    )
    db.add(coffee)
    db.commit()
    db.refresh(coffee)
    return {"coffee_id": coffee.id, "name": coffee.name, "status": coffee.status}
