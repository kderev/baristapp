"""Coffee Budget ORM models: expenses ledger, budget settings, and budget history."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow

DEFAULT_CAFE_PRICES: dict[str, float] = {
    "espresso": 2.50,
    "double_espresso": 3.50,
    "cappuccino": 4.20,
    "latte": 4.80,
    "flat_white": 4.50,
    "americano": 3.80,
    "filter": 4.00,
    "cold_brew": 4.50,
}


class BudgetExpense(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persisted coffee-related expense entry, optionally linked to a bag or piece of equipment."""

    __tablename__ = "budget_expenses"
    excluded: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", nullable=False)

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(
        String(48), default="other", index=True, nullable=False
    )
    price: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    unit: Mapped[str | None] = mapped_column(String(32), nullable=True)
    purchase_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    vendor: Mapped[str | None] = mapped_column(String(160), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    receipt_photo_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    # Optional links to avoid double data entry (SET NULL preserves financial history)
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
    accessory_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("accessories.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    amortization_shots: Mapped[int | None] = mapped_column(Integer, nullable=True)


class BudgetSettings(Base):
    """Per-user financial targets, coffee shop reference prices, and amortization defaults."""

    __tablename__ = "budget_settings"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    monthly_budget: Mapped[float | None] = mapped_column(Float, nullable=True)
    annual_budget: Mapped[float | None] = mapped_column(Float, nullable=True)
    savings_goal: Mapped[float | None] = mapped_column(Float, nullable=True)
    savings_goal_label: Mapped[str | None] = mapped_column(String(160), nullable=True)
    include_amortization_default: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    default_machine_amortization_shots: Mapped[int] = mapped_column(
        Integer, default=1500, nullable=False
    )
    default_grinder_amortization_shots: Mapped[int] = mapped_column(
        Integer, default=2500, nullable=False
    )
    default_milk_cost: Mapped[float] = mapped_column(Float, default=0.25, nullable=False)
    default_consumable_cost: Mapped[float] = mapped_column(Float, default=0.05, nullable=False)
    cafe_prices: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=lambda: dict(DEFAULT_CAFE_PRICES), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False,
    )


class BudgetHistory(UUIDPrimaryKeyMixin, Base):
    """Historical record of monthly and annual budget targets set by the user."""

    __tablename__ = "budget_history"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "period_type",
            "period_key",
            name="uq_budget_history_user_period",
        ),
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    period_type: Mapped[str] = mapped_column(String(16), nullable=False)  # monthly | annual
    period_key: Mapped[str] = mapped_column(String(16), nullable=False)  # YYYY-MM or YYYY
    budget_amount: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="EUR", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
