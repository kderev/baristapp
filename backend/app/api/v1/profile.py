"""Barista profile and personalized onboarding endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models.equipment import Accessory, Grinder, Machine
from app.models.user import User, UserProfile
from app.schemas.profile import OnboardingRequest, ProfileResponse, ProfileUpdate

router = APIRouter(prefix="/profile", tags=["profile"])


def _serialize_profile(profile: UserProfile) -> ProfileResponse:
    extra = profile.extra_preferences or {}
    resp = ProfileResponse.model_validate(profile)
    resp.last_seen_release = extra.get("last_seen_release")
    return resp


def _get_or_create_profile(db: Session, user: User) -> UserProfile:
    profile = db.get(UserProfile, user.id)
    if profile is None:
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("", response_model=ProfileResponse)
def get_profile(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, user)
    return _serialize_profile(profile)


@router.patch("", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, user)
    updates = payload.model_dump(exclude_unset=True)
    if "last_seen_release" in updates:
        seen = updates.pop("last_seen_release")
        extra = dict(profile.extra_preferences or {})
        if seen:
            extra["last_seen_release"] = seen.strip()
        else:
            extra.pop("last_seen_release", None)
        profile.extra_preferences = extra
    for field, value in updates.items():
        if field == "display_name" and isinstance(value, str):
            value = value.strip() or None
        setattr(profile, field, value)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return _serialize_profile(profile)


@router.post("/onboarding", response_model=ProfileResponse)
def complete_onboarding(
    payload: OnboardingRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, user)

    if payload.display_name is not None:
        profile.display_name = payload.display_name.strip() or None
    profile.experience_level = payload.experience_level
    profile.goals = payload.goals
    profile.preferred_methods = payload.preferred_methods
    profile.preferred_drinks = payload.preferred_drinks
    profile.aroma_preferences = payload.aroma_preferences
    profile.preferred_roast_levels = payload.preferred_roast_levels
    if payload.locale is not None:
        profile.locale = payload.locale
    if payload.theme is not None:
        profile.theme = payload.theme
    profile.onboarding_completed = True
    extra = dict(profile.extra_preferences or {})
    extra.setdefault("last_seen_release", get_settings().app_version)
    profile.extra_preferences = extra
    db.add(profile)

    if payload.machine is not None:
        from sqlalchemy import select

        for prev_m in db.scalars(
            select(Machine).where(Machine.user_id == user.id, Machine.is_default.is_(True))
        ):
            prev_m.is_default = False
        db.add(
            Machine(
                user_id=user.id,
                brand=payload.machine.brand.strip(),
                model=payload.machine.model.strip(),
                machine_type=payload.machine.machine_type,
                portafilter_diameter_mm=payload.machine.portafilter_diameter_mm,
                is_default=True,
            )
        )

    if payload.grinder is not None:
        from sqlalchemy import select

        for prev_g in db.scalars(
            select(Grinder).where(Grinder.user_id == user.id, Grinder.is_default.is_(True))
        ):
            prev_g.is_default = False
        db.add(
            Grinder(
                user_id=user.id,
                brand=payload.grinder.brand.strip(),
                model=payload.grinder.model.strip(),
                grinder_type=payload.grinder.grinder_type,
                adjustment_type=payload.grinder.adjustment_type,
                adjustment_unit=payload.grinder.adjustment_unit,
                is_default=True,
            )
        )

    for acc in payload.accessories:
        db.add(
            Accessory(
                user_id=user.id,
                name=acc.name.strip(),
                category=acc.category,
            )
        )

    db.commit()
    db.refresh(profile)
    return _serialize_profile(profile)
