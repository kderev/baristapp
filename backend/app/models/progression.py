"""Phase 3 ORM models: Recipes, Maintenance schedules & logs, and Barista Academy progress."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class Recipe(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "recipes"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(
        String(48), default="espresso", nullable=False, index=True
    )
    difficulty: Mapped[str] = mapped_column(String(24), default="beginner", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    ingredients: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    steps: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    equipment_needed: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    recommended_params: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    tips: Mapped[str | None] = mapped_column(Text, nullable=True)
    alternatives: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Optional associations (SET NULL to preserve recipe if linked item is deleted)
    coffee_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("coffees.id", ondelete="SET NULL"), nullable=True
    )
    machine_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("machines.id", ondelete="SET NULL"), nullable=True
    )
    grinder_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("grinders.id", ondelete="SET NULL"), nullable=True
    )
    source_extraction_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("extractions.id", ondelete="SET NULL"), nullable=True
    )


class MaintenanceSchedule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "maintenance_schedules"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    task_type: Mapped[str] = mapped_column(String(48), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    equipment_kind: Mapped[str] = mapped_column(String(24), default="machine", nullable=False)
    equipment_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    equipment_name_snapshot: Mapped[str | None] = mapped_column(String(200), nullable=True)
    interval_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    interval_extractions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_performed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class MaintenanceLog(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "maintenance_logs"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    schedule_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("maintenance_schedules.id", ondelete="SET NULL"),
        nullable=True,
    )
    task_type: Mapped[str] = mapped_column(String(48), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    equipment_kind: Mapped[str] = mapped_column(String(24), default="machine", nullable=False)
    equipment_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    equipment_name_snapshot: Mapped[str | None] = mapped_column(String(200), nullable=True)
    performed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )
    next_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class AcademyProgress(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "academy_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_slug", name="uq_academy_user_lesson"),)

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    lesson_slug: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    quiz_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    quiz_total: Mapped[int | None] = mapped_column(Integer, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
