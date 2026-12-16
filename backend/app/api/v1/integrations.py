"""Notifications, ntfy, Home Assistant REST sensor/webhooks, and voluntary recipe sharing endpoints."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import re
import secrets
from datetime import UTC, datetime
from typing import Any

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.api.v1.auth import _enforce_rate_limit
from app.api.v1.maintenance import evaluate_schedules
from app.core.config import Settings, get_settings
from app.core.crypto import decrypt_secret, encrypt_secret, mask_api_key, validate_outbound_url
from app.core.database import get_db
from app.core.security import hash_session_token
from app.models.coffee import Coffee, CoffeeBag
from app.models.dial_in import DialInSession
from app.models.extraction import Extraction
from app.models.integrations import NotificationPreference, SharedRecipeLink
from app.models.progression import MaintenanceSchedule, Recipe
from app.models.user import User

logger = logging.getLogger("baristapp.integrations")

_NTFY_TOPIC_RE = re.compile(r"^[A-Za-z0-9._-]{1,120}\Z")

router = APIRouter(prefix="/integrations", tags=["integrations"])


def _validate_ntfy_topic(topic: str) -> str:
    cleaned = topic.strip()
    if not _NTFY_TOPIC_RE.match(cleaned) or ".." in cleaned:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid ntfy topic name (allowed: letters, digits, '.', '_', '-').",
        )
    return cleaned


def _get_or_create_prefs(db: Session, user_id: str) -> NotificationPreference:
    prefs = db.scalar(
        select(NotificationPreference).where(NotificationPreference.user_id == user_id)
    )
    if prefs is None:
        prefs = NotificationPreference(user_id=user_id)
        db.add(prefs)
        try:
            db.commit()
            db.refresh(prefs)
        except IntegrityError:
            db.rollback()
            prefs = db.scalar(
                select(NotificationPreference).where(NotificationPreference.user_id == user_id)
            )
            assert prefs is not None
    return prefs


def _serialize_prefs(prefs: NotificationPreference) -> dict[str, Any]:
    return {
        "low_stock_enabled": prefs.low_stock_enabled,
        "low_stock_threshold_g": prefs.low_stock_threshold_g,
        "maintenance_enabled": prefs.maintenance_enabled,
        "dial_in_enabled": prefs.dial_in_enabled,
        "monthly_recap_enabled": prefs.monthly_recap_enabled,
        "ntfy_url": prefs.ntfy_url,
        "ntfy_topic": prefs.ntfy_topic,
        "webhook_url": prefs.webhook_url,
        "has_webhook_secret": bool(prefs.encrypted_webhook_secret),
        "has_ha_token": bool(prefs.ha_token_hash),
        "ha_token_hint": prefs.ha_token_hint,
    }


class PreferencesUpdate(BaseModel):
    low_stock_enabled: bool | None = None
    low_stock_threshold_g: float | None = Field(default=None, ge=5, le=1000)
    maintenance_enabled: bool | None = None
    dial_in_enabled: bool | None = None
    monthly_recap_enabled: bool | None = None
    ntfy_url: str | None = Field(default=None, max_length=500)
    ntfy_topic: str | None = Field(default=None, max_length=120)
    webhook_url: str | None = Field(default=None, max_length=500)
    webhook_secret: str | None = Field(default=None, max_length=256)
    clear_webhook_secret: bool = False


@router.get("/preferences")
def get_integration_preferences(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return _serialize_prefs(_get_or_create_prefs(db, user.id))


@router.patch("/preferences")
def update_integration_preferences(
    payload: PreferencesUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    prefs = _get_or_create_prefs(db, user.id)
    updates = payload.model_dump(exclude_unset=True)
    raw_secret = updates.pop("webhook_secret", None)
    clear_secret = updates.pop("clear_webhook_secret", False)

    if updates.get("ntfy_url"):
        updates["ntfy_url"] = validate_outbound_url(updates["ntfy_url"], allow_local_network=settings.permits_local_network(user.role))
    elif "ntfy_url" in updates:
        updates["ntfy_url"] = None

    if updates.get("ntfy_topic"):
        updates["ntfy_topic"] = _validate_ntfy_topic(updates["ntfy_topic"])
    elif "ntfy_topic" in updates:
        updates["ntfy_topic"] = None

    if updates.get("webhook_url"):
        updates["webhook_url"] = validate_outbound_url(
            updates["webhook_url"], allow_local_network=settings.permits_local_network(user.role)
        )
    elif "webhook_url" in updates:
        updates["webhook_url"] = None

    for k, v in updates.items():
        setattr(prefs, k, v)

    if clear_secret:
        prefs.encrypted_webhook_secret = None
    elif raw_secret and raw_secret.strip():
        prefs.encrypted_webhook_secret = encrypt_secret(
            raw_secret.strip(), settings.resolve_secret_key()
        )

    db.add(prefs)
    db.commit()
    db.refresh(prefs)
    return _serialize_prefs(prefs)


@router.get("/notifications")
def list_active_notifications(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """Compute real, actionable in-app notifications respecting user category toggles."""
    prefs = _get_or_create_prefs(db, user.id)
    alerts: list[dict[str, Any]] = []

    if prefs.low_stock_enabled:
        low_bags = list(
            db.scalars(
                select(CoffeeBag)
                .options(selectinload(CoffeeBag.coffee))
                .where(
                    CoffeeBag.user_id == user.id,
                    CoffeeBag.status == "active",
                    CoffeeBag.remaining_weight_g.is_not(None),
                    CoffeeBag.remaining_weight_g <= prefs.low_stock_threshold_g,
                )
            )
        )
        for b in low_bags:
            alerts.append(
                {
                    "category": "low_stock",
                    "severity": "warning",
                    "title": b.coffee.name if b.coffee else "Coffee bag",
                    "detail": f"{b.remaining_weight_g} g",
                    "link": f"/coffees/{b.coffee_id}",
                }
            )

    if prefs.maintenance_enabled:
        schedules = list(
            db.scalars(
                select(MaintenanceSchedule).where(
                    MaintenanceSchedule.user_id == user.id,
                    MaintenanceSchedule.is_active.is_(True),
                )
            )
        )
        for st in evaluate_schedules(db, user.id, schedules):
            if st.is_due:
                alerts.append(
                    {
                        "category": "maintenance",
                        "severity": "warning",
                        "title": st.title,
                        "detail": st.due_reason or "Due",
                        "link": "/maintenance",
                    }
                )

    if prefs.dial_in_enabled:
        active_sessions = list(
            db.scalars(
                select(DialInSession).where(
                    DialInSession.user_id == user.id, DialInSession.status == "active"
                )
            )
        )
        for sess in active_sessions:
            alerts.append(
                {
                    "category": "dial_in",
                    "severity": "info",
                    "title": f"Dial-in: {sess.coffee_name_snapshot or sess.method}",
                    "detail": "Active",
                    "link": f"/dial-in/{sess.id}",
                }
            )

    return alerts


@router.post("/test-ntfy")
def test_ntfy_notification(
    settings: Settings = Depends(get_settings),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    prefs = _get_or_create_prefs(db, user.id)
    if not prefs.ntfy_url or not prefs.ntfy_topic:
        raise HTTPException(status_code=400, detail="Configure ntfy URL and topic first.")
    topic = _validate_ntfy_topic(prefs.ntfy_topic)
    target = f"{validate_outbound_url(prefs.ntfy_url, allow_local_network=settings.permits_local_network(user.role))}/{topic}"
    try:
        resp = httpx.post(
            target,
            content=b"BaristApp test notification",
            headers={"Title": "BaristApp"},
            timeout=10.0,
            follow_redirects=False,
        )
        return {"ok": resp.is_success, "status_code": resp.status_code}
    except httpx.HTTPError as exc:
        logger.warning("ntfy request failed: %s", type(exc).__name__)
        raise HTTPException(status_code=502, detail="Unable to reach ntfy server.") from exc


@router.post("/test-webhook")
def test_webhook(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    prefs = _get_or_create_prefs(db, user.id)
    if not prefs.webhook_url:
        raise HTTPException(status_code=400, detail="Configure a webhook URL first.")
    target = validate_outbound_url(prefs.webhook_url, allow_local_network=settings.permits_local_network(user.role))
    body_bytes = json.dumps(
        {"event": "baristapp.test", "timestamp": datetime.now(UTC).isoformat()},
        separators=(",", ":"),
    ).encode("utf-8")
    headers: dict[str, str] = {"Content-Type": "application/json"}
    webhook_secret = decrypt_secret(prefs.encrypted_webhook_secret, settings.resolve_secret_key())
    if webhook_secret:
        sig = hmac.new(webhook_secret.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
        headers["X-BaristApp-Signature"] = f"sha256={sig}"
    try:
        resp = httpx.post(
            target,
            content=body_bytes,
            headers=headers,
            timeout=10.0,
            follow_redirects=False,
        )
        return {"ok": resp.is_success, "status_code": resp.status_code}
    except httpx.HTTPError as exc:
        logger.warning("Webhook request failed: %s", type(exc).__name__)
        raise HTTPException(status_code=502, detail="Unable to reach webhook endpoint.") from exc


# --- Home Assistant Read-Only Sensor Token & Endpoint ---


@router.post("/home-assistant/token")
def generate_home_assistant_token(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    """Generate a revocable read-only Bearer token for Home Assistant REST sensors."""
    prefs = _get_or_create_prefs(db, user.id)
    raw_token = f"bha_{secrets.token_urlsafe(32)}"
    prefs.ha_token_hash = hash_session_token(raw_token, settings.resolve_secret_key())
    prefs.ha_token_hint = mask_api_key(raw_token)
    db.add(prefs)
    db.commit()
    return {
        "token": raw_token,
        "hint": prefs.ha_token_hint,
        "note": "Save this token now; it will not be displayed again.",
    }


@router.delete("/home-assistant/token", status_code=status.HTTP_204_NO_CONTENT)
def revoke_home_assistant_token(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Revoke the active Home Assistant Bearer token."""
    prefs = _get_or_create_prefs(db, user.id)
    prefs.ha_token_hash = None
    prefs.ha_token_hint = None
    db.add(prefs)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/home-assistant/summary")
def get_home_assistant_summary(
    request: Request,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """Read-only Home Assistant REST sensor endpoint authenticated via dedicated Bearer token."""
    _enforce_rate_limit(request, "ha_summary", settings)
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required."
        )
    raw_token = authorization.removeprefix("Bearer ").strip()
    token_hash = hash_session_token(raw_token, settings.resolve_secret_key())
    prefs = db.scalar(
        select(NotificationPreference).where(NotificationPreference.ha_token_hash == token_hash)
    )
    if prefs is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Home Assistant token."
        )

    owner = db.get(User, prefs.user_id)
    if owner is None or not owner.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Account inactive."
        )

    user_id = prefs.user_id
    active_coffee = db.scalar(
        select(Coffee)
        .options(selectinload(Coffee.bags))
        .where(Coffee.user_id == user_id, Coffee.status == "active")
        .order_by(Coffee.updated_at.desc())
        .limit(1)
    )
    active_bag = (
        next((b for b in active_coffee.bags if b.status == "active"), None)
        if active_coffee
        else None
    )

    today_start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    shots_today = int(
        db.scalar(
            select(func.count())
            .select_from(Extraction)
            .where(Extraction.user_id == user_id, Extraction.extracted_at >= today_start)
        )
        or 0
    )
    total_shots = int(
        db.scalar(select(func.count()).select_from(Extraction).where(Extraction.user_id == user_id))
        or 0
    )

    schedules = list(
        db.scalars(
            select(MaintenanceSchedule).where(
                MaintenanceSchedule.user_id == user_id, MaintenanceSchedule.is_active.is_(True)
            )
        )
    )
    due_maintenance = sum(1 for st in evaluate_schedules(db, user_id, schedules) if st.is_due)

    return {
        "active_coffee": active_coffee.name if active_coffee else None,
        "active_coffee_roaster": active_coffee.roaster if active_coffee else None,
        "remaining_weight_g": active_bag.remaining_weight_g if active_bag else None,
        "shots_today": shots_today,
        "total_shots": total_shots,
        "due_maintenance_count": due_maintenance,
    }


# --- Voluntary Recipe Sharing ---


@router.post("/recipes/{recipe_id}/share", status_code=201)
def share_personal_recipe(
    recipe_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    recipe = db.scalar(select(Recipe).where(Recipe.id == recipe_id, Recipe.user_id == user.id))
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    token = secrets.token_urlsafe(24)
    link = SharedRecipeLink(user_id=user.id, recipe_id=recipe.id, share_token=token, is_active=True)
    db.add(link)
    db.commit()
    return {"share_token": token, "share_path": f"/api/v1/integrations/shared-recipes/{token}"}


@router.get("/shared-recipes/{share_token}")
def get_shared_recipe(
    share_token: str,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Read-only shared recipe view exposing ONLY the voluntarily shared recipe, zero personal user data."""
    link = db.scalar(
        select(SharedRecipeLink).where(
            SharedRecipeLink.share_token == share_token, SharedRecipeLink.is_active.is_(True)
        )
    )
    if link is None:
        raise HTTPException(status_code=404, detail="Shared recipe not found.")
    recipe = db.get(Recipe, link.recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe no longer exists.")
    return {
        "title": recipe.title,
        "category": recipe.category,
        "difficulty": recipe.difficulty,
        "description": recipe.description,
        "ingredients": recipe.ingredients,
        "steps": recipe.steps,
        "equipment_needed": recipe.equipment_needed,
        "recommended_params": recipe.recommended_params,
        "tips": recipe.tips,
        "alternatives": recipe.alternatives,
    }
