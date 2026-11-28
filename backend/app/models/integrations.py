"""Phase 4 ORM models: notification preferences, webhooks/Home Assistant token, and voluntary recipe sharing."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class NotificationPreference(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "notification_preferences"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    low_stock_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    low_stock_threshold_g: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    maintenance_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    dial_in_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    monthly_recap_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Optional external integrations (LAN-friendly for Home Assistant / self-hosted ntfy)
    ntfy_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    ntfy_topic: Mapped[str | None] = mapped_column(String(120), nullable=True)
    webhook_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    encrypted_webhook_secret: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Revocable read-only Bearer token hash for Home Assistant REST sensors
    ha_token_hash: Mapped[str | None] = mapped_column(
        String(128), unique=True, index=True, nullable=True
    )
    ha_token_hint: Mapped[str | None] = mapped_column(String(24), nullable=True)


class SharedRecipeLink(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "shared_recipe_links"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    recipe_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("recipes.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    share_token: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
