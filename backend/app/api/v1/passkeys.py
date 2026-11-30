"""WebAuthn / Passkey (Face ID, Touch ID) registration and passwordless login endpoints."""

from __future__ import annotations

import json
import logging
import secrets
import threading
import time
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from webauthn import (
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers import base64url_to_bytes, bytes_to_base64url
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app.api.deps import get_current_user
from app.api.v1.auth import (
    _build_session_response,
    _create_session_cookie,
    _enforce_rate_limit,
)
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.user import User, WebAuthnCredential
from app.schemas.auth import AuthSessionResponse

logger = logging.getLogger("baristapp.passkeys")

router = APIRouter(prefix="/auth/passkeys", tags=["auth"])

# Short-lived in-memory challenge store (single-worker SQLite deployment)
# key -> (challenge_bytes, user_id_or_none, expires_monotonic)
_CHALLENGES: dict[str, tuple[bytes, str | None, float]] = {}
_CHALLENGES_LOCK = threading.Lock()
_CHALLENGE_TTL_S = 300.0
_MAX_CHALLENGES = 1024


def _purge_expired_challenges_locked() -> None:
    now = time.monotonic()
    expired = [k for k, (_, _, exp) in _CHALLENGES.items() if exp <= now]
    for k in expired:
        _CHALLENGES.pop(k, None)
    if len(_CHALLENGES) >= _MAX_CHALLENGES:
        oldest = sorted(_CHALLENGES.items(), key=lambda kv: kv[1][2])[: len(_CHALLENGES) // 2]
        for k, _ in oldest:
            _CHALLENGES.pop(k, None)


def _store_challenge(challenge: bytes, user_id: str | None) -> str:
    with _CHALLENGES_LOCK:
        _purge_expired_challenges_locked()
        token = secrets.token_urlsafe(24)
        _CHALLENGES[token] = (challenge, user_id, time.monotonic() + _CHALLENGE_TTL_S)
        return token


def _pop_challenge(token: str) -> tuple[bytes, str | None]:
    with _CHALLENGES_LOCK:
        _purge_expired_challenges_locked()
        entry = _CHALLENGES.pop(token, None)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passkey challenge expired or invalid. Please try again.",
        )
    challenge, user_id, exp = entry
    if exp <= time.monotonic():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passkey challenge expired. Please try again.",
        )
    return challenge, user_id


def _resolve_rp_and_origin(request: Request, settings: Settings) -> tuple[str, str]:
    """Derive WebAuthn rp_id and expected_origin safely using configured allowlists when set.

    Never reads raw untrusted X-Forwarded-* headers directly; relies on configured settings or
    uvicorn's --forwarded-allow-ips-validated request URL.
    """
    allowed_origins = settings.webauthn_allowed_origin_list
    origin_hdr = (request.headers.get("origin") or "").strip().rstrip("/")

    derived_origin: str | None = None
    derived_host: str | None = None

    if origin_hdr:
        parsed = urlparse(origin_hdr)
        if parsed.scheme in {"http", "https"} and parsed.hostname:
            port_part = f":{parsed.port}" if parsed.port else ""
            derived_origin = f"{parsed.scheme}://{parsed.hostname}{port_part}"
            derived_host = parsed.hostname

    if allowed_origins:
        if derived_origin is None or derived_origin not in allowed_origins:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Request origin is not permitted for WebAuthn on this instance.",
            )
        rp_id = settings.webauthn_rp_id.strip() or (derived_host or "localhost")
        return rp_id, derived_origin

    if derived_origin and derived_host:
        rp_id = settings.webauthn_rp_id.strip() or derived_host
        return rp_id, derived_origin

    proto = request.url.scheme or "http"
    hostname = request.url.hostname or "localhost"
    port = request.url.port
    default_port = (proto == "http" and port == 80) or (proto == "https" and port == 443)
    port_part = f":{port}" if port and not default_port else ""
    rp_id = settings.webauthn_rp_id.strip() or hostname
    return rp_id, f"{proto}://{hostname}{port_part}"


class PasskeySummary(BaseModel):
    id: str
    device_name: str
    created_at: datetime
    last_used_at: datetime | None


class PasskeyRegisterVerifyRequest(BaseModel):
    challenge_token: str
    credential: dict[str, Any]
    device_name: str = Field(default="iPhone / Passkey", min_length=1, max_length=120)


class PasskeyLoginOptionsRequest(BaseModel):
    email: str | None = None


class PasskeyLoginVerifyRequest(BaseModel):
    challenge_token: str
    credential: dict[str, Any]


@router.get("", response_model=list[PasskeySummary])
def list_passkeys(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PasskeySummary]:
    rows = list(
        db.scalars(
            select(WebAuthnCredential)
            .where(WebAuthnCredential.user_id == user.id)
            .order_by(WebAuthnCredential.created_at.desc())
        ).all()
    )
    return [
        PasskeySummary(
            id=r.id,
            device_name=r.device_name,
            created_at=r.created_at,
            last_used_at=r.last_used_at,
        )
        for r in rows
    ]


@router.post("/register/options")
def begin_passkey_registration(
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    rp_id, _ = _resolve_rp_and_origin(request, settings)
    existing = list(
        db.scalars(select(WebAuthnCredential).where(WebAuthnCredential.user_id == user.id)).all()
    )
    exclude = [
        PublicKeyCredentialDescriptor(id=base64url_to_bytes(c.credential_id))
        for c in existing
    ]
    display_name = (
        user.profile.display_name if user.profile and user.profile.display_name else user.email
    )
    options = generate_registration_options(
        rp_id=rp_id,
        rp_name="BaristApp",
        user_id=user.id.encode("utf-8"),
        user_name=user.email,
        user_display_name=display_name,
        exclude_credentials=exclude,
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.REQUIRED,
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
    )
    challenge_token = _store_challenge(options.challenge, user.id)
    return {
        "challenge_token": challenge_token,
        "options": json.loads(options_to_json(options)),
    }


@router.post("/register/verify", response_model=PasskeySummary, status_code=status.HTTP_201_CREATED)
def finish_passkey_registration(
    payload: PasskeyRegisterVerifyRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> PasskeySummary:
    challenge, expected_user_id = _pop_challenge(payload.challenge_token)
    if expected_user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid challenge owner.")

    rp_id, expected_origin = _resolve_rp_and_origin(request, settings)
    try:
        verified = verify_registration_response(
            credential=payload.credential,
            expected_challenge=challenge,
            expected_rp_id=rp_id,
            expected_origin=expected_origin,
            require_user_verification=True,
        )
    except Exception as exc:
        logger.warning("Passkey registration verification failed: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passkey registration verification failed.",
        ) from exc

    cred_id_b64 = bytes_to_base64url(verified.credential_id)
    pub_key_b64 = bytes_to_base64url(verified.credential_public_key)

    existing = db.scalar(
        select(WebAuthnCredential).where(WebAuthnCredential.credential_id == cred_id_b64)
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This passkey is already registered.",
        )

    transports = payload.credential.get("response", {}).get("transports") or []
    row = WebAuthnCredential(
        user_id=user.id,
        credential_id=cred_id_b64,
        public_key=pub_key_b64,
        sign_count=verified.sign_count,
        device_name=payload.device_name.strip() or "Passkey",
        transports=transports if isinstance(transports, list) else [],
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This passkey is already registered.",
        ) from exc
    db.refresh(row)

    return PasskeySummary(
        id=row.id,
        device_name=row.device_name,
        created_at=row.created_at,
        last_used_at=row.last_used_at,
    )


@router.delete("/{passkey_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_passkey(
    passkey_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    row = db.scalar(
        select(WebAuthnCredential).where(
            WebAuthnCredential.id == passkey_id,
            WebAuthnCredential.user_id == user.id,
        )
    )
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Passkey not found.")
    db.delete(row)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/login/options")
def begin_passkey_login(
    payload: PasskeyLoginOptionsRequest,
    request: Request,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    _enforce_rate_limit(request, "passkey_login", settings)
    rp_id, _ = _resolve_rp_and_origin(request, settings)

    total_passkeys = int(db.scalar(select(func.count()).select_from(WebAuthnCredential)) or 0)
    if total_passkeys == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No passkey registered yet. Sign in with your password and enable Face ID in Settings.",
        )

    # Never dump cross-user credential IDs or leak email existence:
    # Always use discoverable credentials (empty allow_credentials) so the authenticator selects
    # the resident passkey for rp_id locally without exposing any user's credential_id list.
    _ = payload
    options = generate_authentication_options(
        rp_id=rp_id,
        allow_credentials=[],
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    challenge_token = _store_challenge(options.challenge, None)
    return {
        "challenge_token": challenge_token,
        "options": json.loads(options_to_json(options)),
    }


@router.post("/login/verify", response_model=AuthSessionResponse)
def finish_passkey_login(
    payload: PasskeyLoginVerifyRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthSessionResponse:
    _enforce_rate_limit(request, "passkey_login", settings)
    challenge, _ = _pop_challenge(payload.challenge_token)

    cred_id = payload.credential.get("id") or payload.credential.get("rawId")
    if not isinstance(cred_id, str) or not cred_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing credential id.")

    cred_row = db.scalar(
        select(WebAuthnCredential).where(WebAuthnCredential.credential_id == cred_id)
    )
    if cred_row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid passkey.")

    rp_id, expected_origin = _resolve_rp_and_origin(request, settings)
    try:
        verified = verify_authentication_response(
            credential=payload.credential,
            expected_challenge=challenge,
            expected_rp_id=rp_id,
            expected_origin=expected_origin,
            credential_public_key=base64url_to_bytes(cred_row.public_key),
            credential_current_sign_count=cred_row.sign_count,
            require_user_verification=True,
        )
    except Exception as exc:
        logger.warning("Passkey authentication verification failed: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Passkey authentication failed.",
        ) from exc

    user = db.scalar(
        select(User).options(selectinload(User.profile)).where(User.id == cred_row.user_id)
    )
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account inactive.")

    cred_row.sign_count = verified.new_sign_count
    cred_row.last_used_at = datetime.now(UTC)
    db.commit()

    session_row = _create_session_cookie(db, user, request, response, settings)
    return _build_session_response(user, session_row)
