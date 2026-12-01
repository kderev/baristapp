"""Coffee catalog and individual bag/lot ORM models."""

from __future__ import annotations

from datetime import date

from sqlalchemy import JSON, Boolean, Date, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Coffee(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Intrinsic characteristics of a coffee (distinct from individual purchased bags/lots)."""

    __tablename__ = "coffees"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    roaster: Mapped[str | None] = mapped_column(String(160), nullable=True)
    roaster_country: Mapped[str | None] = mapped_column(String(120), nullable=True)
    origin_country: Mapped[str | None] = mapped_column(String(120), nullable=True)
    region: Mapped[str | None] = mapped_column(String(160), nullable=True)
    farm_or_producer: Mapped[str | None] = mapped_column(String(160), nullable=True)
    varietal: Mapped[str | None] = mapped_column(String(160), nullable=True)
    altitude: Mapped[str | None] = mapped_column(String(80), nullable=True)
    process: Mapped[str | None] = mapped_column(String(120), nullable=True)
    roast_level: Mapped[str | None] = mapped_column(String(32), nullable=True)
    advertised_notes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    perceived_notes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="in_stock", nullable=False, index=True)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    personal_rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    roaster_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    photo_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    bags: Mapped[list[CoffeeBag]] = relationship(
        back_populates="coffee",
        cascade="all, delete-orphan",
        order_by="CoffeeBag.created_at.desc()",
    )


class CoffeeBag(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A specific purchased bag/lot of a Coffee, enabling re-buying without losing history."""

    __tablename__ = "coffee_bags"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    coffee_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("coffees.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    roast_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    opened_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    finished_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    initial_weight_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    remaining_weight_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    price: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False, index=True)
    lot_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    coffee: Mapped[Coffee] = relationship(back_populates="bags")
