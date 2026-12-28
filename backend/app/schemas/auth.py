"""Authentication request and response schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.common_time import UtcDateTime


class AuthStatusResponse(BaseModel):
    initialized: bool
    allow_registration: bool
    authenticated: bool
    has_passkeys: bool = False


class BootstrapRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    display_name: str | None = Field(default=None, max_length=120)
    locale: str = Field(default="fr", pattern="^(fr|en)$")


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    display_name: str | None = Field(default=None, max_length=120)
    locale: str = Field(default="fr", pattern="^(fr|en)$")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    role: str
    is_active: bool
    created_at: UtcDateTime


class AuthSessionResponse(BaseModel):
    user: UserSummary
    csrf_token: str
    onboarding_completed: bool
    display_name: str | None
    locale: str
    theme: str
    last_seen_release: str | None = None


class DeleteAccountRequest(BaseModel):
    password: str = Field(min_length=1, max_length=128)
    confirm_text: str = Field(min_length=1, max_length=32)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=10, max_length=128)


class ActiveSession(BaseModel):
    id: str
    user_agent: str | None
    created_at: UtcDateTime
    last_seen_at: UtcDateTime
    expires_at: UtcDateTime
    current: bool
