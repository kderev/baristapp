"""Coffee Discovery endpoints grounded in real user preferences with Wishlist saving."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.coffee import Coffee
from app.models.user import User, UserProfile
from app.services.discovery import ORIGIN_PROFILES, build_coffee_discovery

router = APIRouter(prefix="/discovery", tags=["discovery"])


@router.get("")
def get_coffee_discovery(
    mode: str = Query(default="match", pattern="^(match|explore)$"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.get(UserProfile, user.id)
    locale = "en" if (profile and profile.locale == "en") else "fr"
    return build_coffee_discovery(db, user.id, mode=mode, locale=locale)


@router.post("/wishlist/{profile_id}", status_code=201)
def save_discovery_to_wishlist(
    profile_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    item = next((p for p in ORIGIN_PROFILES if p["id"] == profile_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Discovery profile not found.")

    profile = db.get(UserProfile, user.id)
    is_fr = not (profile and profile.locale == "en")
    origin_name = item["origin_country"] if is_fr else item["origin_country_en"]

    coffee = Coffee(
        user_id=user.id,
        name=f"{origin_name} {item['region']} ({item['process']})",
        origin_country=origin_name,
        region=item["region"],
        varietal=item["varietal"],
        process=item["process"],
        roast_level=item["roast_level"],
        advertised_notes=item["notes_fr"] if is_fr else item["notes_en"],
        status="wishlist",
        comments="Ajouté depuis Découverte BaristApp (profil générique à explorer chez votre torréfacteur)."
        if is_fr
        else "Saved from BaristApp Discovery (generic origin profile to look for at your local roaster).",
    )
    db.add(coffee)
    db.commit()
    db.refresh(coffee)
    return {"coffee_id": coffee.id, "name": coffee.name, "status": coffee.status}
