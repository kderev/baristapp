"""AI provider configuration and conversational coach ORM models."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class AIProviderConfig(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Per-user optional AI provider settings with Fernet-encrypted API key."""

    __tablename__ = "ai_provider_configs"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    provider: Mapped[str] = mapped_column(String(32), default="none", nullable=False)
    model_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    api_base_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    encrypted_api_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    key_hint: Mapped[str | None] = mapped_column(String(24), nullable=True)
    temperature: Mapped[float] = mapped_column(Float, default=0.3, nullable=False)
    max_tokens: Mapped[int] = mapped_column(Integer, default=900, nullable=False)
    monthly_request_limit: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    requests_used_month: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    usage_month_key: Mapped[str | None] = mapped_column(String(7), nullable=True)
    share_profile_context: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    allow_image_scan_external: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CoachConversation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "coach_conversations"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), default="Barista Coach", nullable=False)
    coffee_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("coffees.id", ondelete="SET NULL"),
        nullable=True,
    )

    messages: Mapped[list[CoachMessage]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="CoachMessage.created_at.asc()",
    )


class CoachMessage(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "coach_messages"

    conversation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("coach_conversations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)  # "user" | "assistant"
    content: Mapped[str] = mapped_column(Text, nullable=False)
    provider_used: Mapped[str | None] = mapped_column(String(48), nullable=True)
    model_used: Mapped[str | None] = mapped_column(String(160), nullable=True)
    estimated_cost_usd: Mapped[float | None] = mapped_column(Float, nullable=True)
    structured_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    conversation: Mapped[CoachConversation] = relationship(back_populates="messages")
