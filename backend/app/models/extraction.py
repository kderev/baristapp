"""Extraction journal, tasting evaluation, and aroma wheel ORM models."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class Extraction(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "extractions"
    __table_args__ = (Index("uq_extractions_user_client", "user_id", "client_id", unique=True),)

    client_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    extracted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        index=True,
        nullable=False,
    )

    # Nullable FKs with SET NULL to guarantee historical preservation on delete
    coffee_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("coffees.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    coffee_bag_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("coffee_bags.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    machine_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("machines.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    grinder_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("grinders.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )

    # Immutable historical snapshots captured at logging time
    coffee_name_snapshot: Mapped[str | None] = mapped_column(String(240), nullable=True)
    machine_name_snapshot: Mapped[str | None] = mapped_column(String(240), nullable=True)
    grinder_name_snapshot: Mapped[str | None] = mapped_column(String(240), nullable=True)
    grinder_unit_snapshot: Mapped[str | None] = mapped_column(String(48), nullable=True)

    # Brew parameters (partial data allowed)
    method: Mapped[str] = mapped_column(String(32), default="espresso", nullable=False, index=True)
    grind_setting: Mapped[str | None] = mapped_column(String(64), nullable=True)
    dose_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    yield_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    duration_s: Mapped[float | None] = mapped_column(Float, nullable=True)
    timer_convention: Mapped[str] = mapped_column(String(32), default="pump_start", nullable=False)
    preinfusion_s: Mapped[float | None] = mapped_column(Float, nullable=True)
    temperature_label: Mapped[str | None] = mapped_column(String(48), nullable=True)
    pressure_bar: Mapped[float | None] = mapped_column(Float, nullable=True)
    basket_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    water_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    puck_prep_quality: Mapped[str | None] = mapped_column(String(32), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_reference: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Server-computed metrics (null when inputs are absent or zero)
    brew_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_flow_rate_g_s: Mapped[float | None] = mapped_column(Float, nullable=True)
    estimated_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    estimated_cost_currency: Mapped[str | None] = mapped_column(String(8), nullable=True)

    # Coffee Budget & Academy interconnections (optional, zero disruption)
    drink_type: Mapped[str | None] = mapped_column(String(48), nullable=True)
    extra_ingredients_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    consumables_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    direct_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    full_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    academy_exercise_id: Mapped[str | None] = mapped_column(
        String(120), index=True, nullable=True
    )

    accessory_links: Mapped[list[ExtractionAccessory]] = relationship(
        back_populates="extraction",
        cascade="all, delete-orphan",
    )
    tasting: Mapped[TastingEvaluation | None] = relationship(
        back_populates="extraction",
        uselist=False,
        cascade="all, delete-orphan",
    )


class ExtractionAccessory(Base):
    __tablename__ = "extraction_accessories"

    extraction_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("extractions.id", ondelete="CASCADE"),
        primary_key=True,
    )
    accessory_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("accessories.id", ondelete="SET NULL"),
        nullable=True,
    )
    accessory_name_snapshot: Mapped[str] = mapped_column(String(180), primary_key=True)

    extraction: Mapped[Extraction] = relationship(back_populates="accessory_links")


class TastingEvaluation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "tasting_evaluations"

    extraction_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("extractions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    overall_rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    acidity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    acidity_quality: Mapped[str | None] = mapped_column(String(32), nullable=True)
    bitterness: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bitterness_quality: Mapped[str | None] = mapped_column(String(32), nullable=True)
    sweetness: Mapped[int | None] = mapped_column(Integer, nullable=True)
    body: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mouthfeel: Mapped[str | None] = mapped_column(String(32), nullable=True)
    astringency: Mapped[int | None] = mapped_column(Integer, nullable=True)
    balance: Mapped[int | None] = mapped_column(Integer, nullable=True)
    finish_length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    intensity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tasting_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    extraction: Mapped[Extraction] = relationship(back_populates="tasting")
    aromas: Mapped[list[TastingAroma]] = relationship(
        back_populates="evaluation",
        cascade="all, delete-orphan",
    )


class TastingAroma(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "tasting_aromas"

    evaluation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("tasting_evaluations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(48), nullable=False)
    descriptor: Mapped[str] = mapped_column(String(80), nullable=False)
    intensity: Mapped[int] = mapped_column(Integer, default=2, nullable=False)

    evaluation: Mapped[TastingEvaluation] = relationship(back_populates="aromas")
