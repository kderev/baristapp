"""Dial-in session and step ORM models for guided coffee calibration."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class DialInSession(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "dial_in_sessions"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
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
        nullable=True,
    )
    grinder_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("grinders.id", ondelete="SET NULL"),
        nullable=True,
    )
    coffee_name_snapshot: Mapped[str | None] = mapped_column(String(240), nullable=True)
    method: Mapped[str] = mapped_column(String(32), default="espresso", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False, index=True)
    goal_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Starting recipe baseline
    starting_dose_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    starting_yield_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    starting_grind_setting: Mapped[str | None] = mapped_column(String(64), nullable=True)

    reference_extraction_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("extractions.id", ondelete="SET NULL"),
        nullable=True,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    steps: Mapped[list[DialInStep]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="DialInStep.step_number.asc()",
    )


class DialInStep(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "dial_in_steps"

    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("dial_in_sessions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)
    extraction_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("extractions.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    variable_changed: Mapped[str | None] = mapped_column(String(64), nullable=True)
    change_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendation_snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    session: Mapped[DialInSession] = relationship(back_populates="steps")
