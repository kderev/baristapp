"""FastAPI dependencies for authentication, CSRF protection, and database sessions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.security import hash_session_token, verify_csrf_token
from app.models.user import User, UserSession


@dataclass
class AuthContext:
    user: User
    session: UserSession


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


def get_optional_auth_context(
    request: Request,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthContext | None:
    raw_token = request.cookies.get(settings.cookie_name)
    if not raw_token:
        return None

    secret_key = settings.resolve_secret_key()
    token_hash = hash_session_token(raw_token, secret_key)

    session_row = db.scalar(
        select(UserSession)
        .options(selectinload(UserSession.user).selectinload(User.profile))
        .where(UserSession.token_hash == token_hash)
    )
    if session_row is None:
        return None

    now = datetime.now(UTC)
    if _ensure_utc(session_row.expires_at) <= now:
        db.delete(session_row)
        db.commit()
        return None

    if not session_row.user or not session_row.user.is_active:
        return None

    if _ensure_utc(session_row.last_seen_at) < now - timedelta(minutes=5):
        session_row.last_seen_at = now
        db.commit()

    return AuthContext(user=session_row.user, session=session_row)


def get_auth_context(
    request: Request,
    ctx: AuthContext | None = Depends(get_optional_auth_context),
) -> AuthContext:
    if ctx is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    # Enforce CSRF token on all state-changing authenticated requests
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        provided_csrf = request.headers.get("X-CSRF-Token")
        if not verify_csrf_token(ctx.session.csrf_token, provided_csrf):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or missing CSRF token.",
            )

    return ctx


def get_current_user(ctx: AuthContext = Depends(get_auth_context)) -> User:
    return ctx.user
