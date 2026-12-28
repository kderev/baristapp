"""Pydantic schemas for AI providers, conversational barista coach, and smart coffee bag scan."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_time import UtcDateTime

AIProviderType = Literal[
    "none",
    "openai",
    "anthropic",
    "gemini",
    "openrouter",
    "ollama",
    "openai_compatible",
]


class AIProviderConfigUpdate(BaseModel):
    enabled: bool | None = None
    provider: AIProviderType | None = None
    model_name: str | None = Field(default=None, max_length=160)
    api_base_url: str | None = Field(default=None, max_length=500)
    api_key: str | None = Field(default=None, max_length=500)
    clear_api_key: bool = False
    temperature: float | None = Field(default=None, ge=0.0, le=1.2)
    max_tokens: int | None = Field(default=None, ge=128, le=4096)
    monthly_request_limit: int | None = Field(default=None, ge=1, le=10000)
    share_profile_context: bool | None = None
    allow_image_scan_external: bool | None = None


class AIProviderConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    enabled: bool
    provider: str
    model_name: str | None
    api_base_url: str | None
    has_api_key: bool
    key_hint: str | None
    temperature: float
    max_tokens: int
    monthly_request_limit: int
    requests_used_month: int
    usage_month_key: str | None
    share_profile_context: bool
    allow_image_scan_external: bool


class AITestConnectionResponse(BaseModel):
    ok: bool
    provider: str
    model: str | None = None
    detail: str
    latency_ms: int | None = None


class CoachAskRequest(BaseModel):
    conversation_id: str | None = Field(default=None, max_length=36)
    coffee_id: str | None = Field(default=None, max_length=36)
    message: str = Field(min_length=1, max_length=3000)
    include_context: bool = True


class CoachMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    role: str
    content: str
    provider_used: str | None
    model_used: str | None
    estimated_cost_usd: float | None
    structured_metadata: dict[str, Any] | None = None
    created_at: UtcDateTime


class CoachConversationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    coffee_id: str | None
    message_count: int = 0
    created_at: UtcDateTime
    updated_at: UtcDateTime


class CoachConversationDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    coffee_id: str | None
    messages: list[CoachMessageResponse] = Field(default_factory=list)
    created_at: UtcDateTime
    updated_at: UtcDateTime


class BagScanResult(BaseModel):
    """Structured editable fields extracted from a coffee bag image without fabricating absent fields."""

    used_provider: str
    name: str | None = None
    roaster: str | None = None
    origin_country: str | None = None
    region: str | None = None
    varietal: str | None = None
    process: str | None = None
    altitude: str | None = None
    roast_level: str | None = None
    advertised_notes: list[str] = Field(default_factory=list)
    roast_date: str | None = None
    initial_weight_g: float | None = None
    uncertain_fields: list[str] = Field(default_factory=list)
    notes: str | None = None
    photo_id: str | None = None
