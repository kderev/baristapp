"""Coffee equipment ORM models: machines, grinders, and accessories."""

from __future__ import annotations

from datetime import date
from typing import Any

from sqlalchemy import JSON, Boolean, Date, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Machine(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "machines"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    brand: Mapped[str] = mapped_column(String(120), nullable=False)
    model: Mapped[str] = mapped_column(String(160), nullable=False)
    machine_type: Mapped[str] = mapped_column(
        String(48), default="espresso_semi_auto", nullable=False
    )
    portafilter_diameter_mm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    compatible_baskets: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    available_settings: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    temperature_options: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    has_preinfusion: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    purchase_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    purchase_currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    amortization_shots: Mapped[int | None] = mapped_column(Integer, nullable=True)
    photo_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    official_docs_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    technical_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    @property
    def display_label(self) -> str:
        return f"{self.brand} {self.model}".strip()


class Grinder(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "grinders"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    brand: Mapped[str] = mapped_column(String(120), nullable=False)
    model: Mapped[str] = mapped_column(String(160), nullable=False)
    grinder_type: Mapped[str] = mapped_column(String(48), default="manual", nullable=False)
    burr_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    burr_diameter_mm: Mapped[float | None] = mapped_column(Float, nullable=True)
    adjustment_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    adjustment_unit: Mapped[str | None] = mapped_column(String(48), nullable=True)
    zero_point_reference: Mapped[str | None] = mapped_column(String(160), nullable=True)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    purchase_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    purchase_currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    amortization_shots: Mapped[int | None] = mapped_column(Integer, nullable=True)
    photo_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    @property
    def display_label(self) -> str:
        return f"{self.brand} {self.model}".strip()


class Accessory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "accessories"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(48), default="other", nullable=False)
    brand: Mapped[str | None] = mapped_column(String(120), nullable=True)
    model: Mapped[str | None] = mapped_column(String(160), nullable=True)
    specs: Mapped[str | None] = mapped_column(Text, nullable=True)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    purchase_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    purchase_currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    amortization_shots: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
