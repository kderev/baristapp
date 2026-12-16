"""Authentication endpoints: bootstrap first admin, login, logout, register, session, account deletion."""

from __future__ import annotations

import threading
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import delete, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import AuthContext, _ensure_utc, get_auth_context, get_optional_auth_context
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.security import (
    auth_rate_limiter,
    generate_csrf_token,
    generate_session_token,
    hash_password,
    hash_session_token,
    needs_rehash,
    verify_dummy_password,
    verify_password,
)
from app.core.uploads import delete_upload_file
from app.models.upload import UploadedFile
from app.models.user import User, UserProfile, UserSession, WebAuthnCredential
from app.schemas.auth import (
    ActiveSession,
    AuthSessionResponse,
    AuthStatusResponse,
    BootstrapRequest,
    ChangePasswordRequest,
    DeleteAccountRequest,
    LoginRequest,
    RegisterRequest,
    UserSummary,
)

router = APIRouter(prefix="/auth", tags=["auth"])
_BOOTSTRAP_LOCK = threading.Lock()


def _client_key(request: Request, action: str) -> str:
    host = request.client.host if request.client else "unknown"
    return f"{action}:{host}"


def _enforce_rate_limit(
    request: Request, action: str, settings: Settings, *, key: str | None = None
) -> None:
    allowed, retry_after = auth_rate_limiter.check(
        key or _client_key(request, action),
        max_attempts=settings.auth_rate_limit_max,
        window_seconds=settings.auth_rate_limit_window_s,
    )
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many authentication attempts. Please wait before retrying.",
            headers={"Retry-After": str(retry_after)},
        )


def _create_session_cookie(
    db: Session,
    user: User,
    request: Request,
    response: Response,
    settings: Settings,
) -> UserSession:
    raw_token = generate_session_token()
    csrf_token = generate_csrf_token()
    secret_key = settings.resolve_secret_key()
    now = datetime.now(UTC)
    expires_at = now + timedelta(days=settings.session_days)

    session_row = UserSession(
        user_id=user.id,
        token_hash=hash_session_token(raw_token, secret_key),
        csrf_token=csrf_token,
        user_agent=(request.headers.get("user-agent") or "")[:512] or None,
        expires_at=expires_at,
        created_at=now,
        last_seen_at=now,
    )
    db.execute(
        delete(UserSession)
        .where(UserSession.expires_at <= now)
        .execution_options(synchronize_session=False)
    )
    db.add(session_row)
    db.commit()
    db.refresh(session_row)

    response.set_cookie(
        key=settings.cookie_name,
        value=raw_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.session_days * 24 * 3600,
        path="/",
    )
    return session_row


def _clear_session_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.cookie_name,
        path="/",
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )


def _build_session_response(user: User, session_row: UserSession) -> AuthSessionResponse:
    profile = user.profile
    extra = (profile.extra_preferences if profile and profile.extra_preferences else {}) or {}
    return AuthSessionResponse(
        user=UserSummary.model_validate(user),
        csrf_token=session_row.csrf_token,
        onboarding_completed=profile.onboarding_completed if profile else False,
        display_name=profile.display_name if profile else None,
        locale=profile.locale if profile else "fr",
        theme=profile.theme if profile else "system",
        last_seen_release=extra.get("last_seen_release"),
    )


@router.get("/status", response_model=AuthStatusResponse)
def get_auth_status(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    ctx: AuthContext | None = Depends(get_optional_auth_context),
) -> AuthStatusResponse:
    user_count = int(db.scalar(select(func.count()).select_from(User)) or 0)
    passkey_count = int(db.scalar(select(func.count()).select_from(WebAuthnCredential)) or 0)
    return AuthStatusResponse(
        initialized=user_count > 0,
        allow_registration=settings.allow_registration,
        authenticated=ctx is not None,
        has_passkeys=passkey_count > 0,
    )


@router.post("/bootstrap", response_model=AuthSessionResponse, status_code=status.HTTP_201_CREATED)
def bootstrap_first_admin(
    payload: BootstrapRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthSessionResponse:
    _enforce_rate_limit(request, "bootstrap", settings)

    # Serialize first-admin creation both in-process and at SQLite write-transaction level
    with _BOOTSTRAP_LOCK:
        if db.bind is not None and db.bind.dialect.name == "sqlite":
            db.rollback()
            db.execute(text("BEGIN IMMEDIATE"))

        existing_count = int(db.scalar(select(func.count()).select_from(User)) or 0)
        if existing_count > 0:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Instance is already initialized. Please sign in instead.",
            )

        normalized_email = payload.email.strip().lower()
        user = User(
            email=normalized_email,
            password_hash=hash_password(payload.password),
            role="admin",
            is_active=True,
        )
        profile = UserProfile(
            user=user,
            display_name=payload.display_name.strip() if payload.display_name else None,
            locale=payload.locale,
            theme="system",
            onboarding_completed=False,
        )
        db.add(user)
        db.add(profile)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Instance is already initialized. Please sign in instead.",
            ) from exc
        db.refresh(user)

    session_row = _create_session_cookie(db, user, request, response, settings)
    user = db.scalar(select(User).options(selectinload(User.profile)).where(User.id == user.id))  # type: ignore[assignment]
    return _build_session_response(user, session_row)


@router.post("/register", response_model=AuthSessionResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthSessionResponse:
    _enforce_rate_limit(request, "register", settings)

    existing_count = int(db.scalar(select(func.count()).select_from(User)) or 0)
    if existing_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please initialize the first administrator account via /auth/bootstrap.",
        )
    if not settings.allow_registration:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public registration is disabled on this instance.",
        )

    normalized_email = payload.email.strip().lower()
    if db.scalar(select(User).where(User.email == normalized_email)) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role="user",
        is_active=True,
    )
    profile = UserProfile(
        user=user,
        display_name=payload.display_name.strip() if payload.display_name else None,
        locale=payload.locale,
        theme="system",
        onboarding_completed=False,
    )
    db.add(user)
    db.add(profile)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    db.refresh(user)

    session_row = _create_session_cookie(db, user, request, response, settings)
    user = db.scalar(select(User).options(selectinload(User.profile)).where(User.id == user.id))  # type: ignore[assignment]
    return _build_session_response(user, session_row)


@router.post("/login", response_model=AuthSessionResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthSessionResponse:
    _enforce_rate_limit(request, "login", settings)

    normalized_email = payload.email.strip().lower()
    _enforce_rate_limit(request, "login", settings, key=f"login-email:{normalized_email}")
    user = db.scalar(
        select(User).options(selectinload(User.profile)).where(User.email == normalized_email)
    )
    if user is None:
        verify_dummy_password(payload.password)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not verify_password(user.password_hash, payload.password) or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(payload.password)
        db.add(user)
        db.commit()

    session_row = _create_session_cookie(db, user, request, response, settings)
    return _build_session_response(user, session_row)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    ctx: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    db.delete(ctx.session)
    db.commit()
    _clear_session_cookie(response, settings)
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers=response.headers)


@router.get("/me", response_model=AuthSessionResponse)
def get_me(ctx: AuthContext = Depends(get_auth_context)) -> AuthSessionResponse:
    return _build_session_response(ctx.user, ctx.session)


@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
def delete_own_account(
    payload: DeleteAccountRequest,
    request: Request,
    response: Response,
    ctx: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    _enforce_rate_limit(request, "delete_account", settings)

    if payload.confirm_text.strip().upper() != "DELETE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please confirm deletion by typing DELETE.",
        )
    if not verify_password(ctx.user.password_hash, payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password.",
        )

    upload_paths = [
        u.relative_path
        for u in db.scalars(select(UploadedFile).where(UploadedFile.user_id == ctx.user.id))
    ]

    db.delete(ctx.user)
    db.commit()

    # Delete files from disk only after the database commit succeeds
    for rel_path in upload_paths:
        delete_upload_file(settings, rel_path)

    _clear_session_cookie(response, settings)
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers=response.headers)


def _other_sessions(ctx: AuthContext):
    return delete(UserSession).where(
        UserSession.user_id == ctx.user.id, UserSession.id != ctx.session.id
    )


@router.post("/change-password", status_code=204)
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    ctx: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    _enforce_rate_limit(request, "change-password", settings)
    if not verify_password(ctx.user.password_hash, payload.current_password):
        raise HTTPException(403, "Invalid current password.")
    ctx.user.password_hash = hash_password(payload.new_password)
    db.execute(_other_sessions(ctx))
    db.commit()
    return Response(status_code=204)


@router.get("/sessions")
def list_sessions(
    ctx: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)
) -> list[ActiveSession]:
    rows = db.scalars(
        select(UserSession)
        .where(UserSession.user_id == ctx.user.id, UserSession.expires_at > datetime.now(UTC))
        .order_by(UserSession.last_seen_at.desc())
    )
    return [
        ActiveSession(
            id=row.id,
            current=row.id == ctx.session.id,
            user_agent=row.user_agent,
            created_at=_ensure_utc(row.created_at),
            last_seen_at=_ensure_utc(row.last_seen_at),
            expires_at=_ensure_utc(row.expires_at),
        )
        for row in rows
    ]


@router.delete("/sessions/others", status_code=204)
def revoke_other_sessions(
    ctx: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)
) -> Response:
    db.execute(_other_sessions(ctx))
    db.commit()
    return Response(status_code=204)


@router.delete("/sessions/{session_id}", status_code=204)
def revoke_session(
    session_id: str, ctx: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)
) -> Response:
    if session_id == ctx.session.id:
        raise HTTPException(400, "Use logout for the current session.")
    result = db.execute(_other_sessions(ctx).where(UserSession.id == session_id))
    if not result.rowcount:
        raise HTTPException(404, "Session not found.")
    db.commit()
    return Response(status_code=204)
