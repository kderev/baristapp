"""Pydantic schemas for Phase 3: Statistics, Taste Profile, Recipes, Maintenance, Academy, and Discovery."""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_time import UtcDateTime

# --- Recipes ---


class RecipeIngredient(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    amount: str = Field(min_length=1, max_length=80)


class RecipeStep(BaseModel):
    title: str = Field(min_length=1, max_length=140)
    instruction: str = Field(min_length=1, max_length=1000)
    duration_s: int | None = Field(default=None, ge=0, le=86400)


class RecipeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(default="espresso", max_length=48)
    difficulty: Literal["beginner", "intermediate", "advanced"] = "beginner"
    description: str | None = Field(default=None, max_length=2000)
    ingredients: list[RecipeIngredient] = Field(default_factory=list, max_length=30)
    steps: list[RecipeStep] = Field(default_factory=list, max_length=30)
    equipment_needed: list[str] = Field(default_factory=list, max_length=20)
    recommended_params: dict[str, Any] = Field(default_factory=dict)
    tips: str | None = Field(default=None, max_length=2000)
    alternatives: str | None = Field(default=None, max_length=2000)
    is_favorite: bool = False
    coffee_id: str | None = Field(default=None, max_length=36)
    machine_id: str | None = Field(default=None, max_length=36)
    grinder_id: str | None = Field(default=None, max_length=36)


class RecipeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, max_length=48)
    difficulty: Literal["beginner", "intermediate", "advanced"] | None = None
    description: str | None = Field(default=None, max_length=2000)
    ingredients: list[RecipeIngredient] | None = Field(default=None, max_length=30)
    steps: list[RecipeStep] | None = Field(default=None, max_length=30)
    equipment_needed: list[str] | None = Field(default=None, max_length=20)
    recommended_params: dict[str, Any] | None = None
    tips: str | None = Field(default=None, max_length=2000)
    alternatives: str | None = Field(default=None, max_length=2000)
    is_favorite: bool | None = None
    coffee_id: str | None = Field(default=None, max_length=36)
    machine_id: str | None = Field(default=None, max_length=36)
    grinder_id: str | None = Field(default=None, max_length=36)


class RecipeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    category: str
    difficulty: str
    description: str | None
    ingredients: list[dict[str, Any]]
    steps: list[dict[str, Any]]
    equipment_needed: list[str]
    recommended_params: dict[str, Any]
    tips: str | None
    alternatives: str | None
    is_favorite: bool
    is_builtin: bool = False
    coffee_id: str | None = None
    machine_id: str | None = None
    grinder_id: str | None = None
    source_extraction_id: str | None = None
    created_at: UtcDateTime | None = None


# --- Maintenance ---


class MaintenanceScheduleCreate(BaseModel):
    task_type: str = Field(min_length=1, max_length=48)
    title: str = Field(min_length=1, max_length=180)
    equipment_kind: Literal["machine", "grinder", "accessory", "general"] = "machine"
    equipment_id: str | None = Field(default=None, max_length=36)
    equipment_name_snapshot: str | None = Field(default=None, max_length=200)
    interval_days: int | None = Field(default=None, ge=1, le=1825)
    interval_extractions: int | None = Field(default=None, ge=1, le=5000)
    notes: str | None = Field(default=None, max_length=2000)


class MaintenanceLogCreate(BaseModel):
    schedule_id: str | None = Field(default=None, max_length=36)
    task_type: str = Field(min_length=1, max_length=48)
    title: str = Field(min_length=1, max_length=180)
    equipment_kind: Literal["machine", "grinder", "accessory", "general"] = "machine"
    equipment_id: str | None = Field(default=None, max_length=36)
    equipment_name_snapshot: str | None = Field(default=None, max_length=200)
    performed_at: UtcDateTime | None = None
    next_due_date: date | None = None
    notes: str | None = Field(default=None, max_length=2000)


class MaintenanceScheduleStatus(BaseModel):
    id: str
    task_type: str
    title: str
    equipment_kind: str
    equipment_id: str | None
    equipment_name_snapshot: str | None
    interval_days: int | None
    interval_extractions: int | None
    last_performed_at: UtcDateTime | None
    notes: str | None
    days_since_last: int | None
    extractions_since_last: int
    is_due: bool
    due_reason: str | None


class MaintenanceLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    schedule_id: str | None
    task_type: str
    title: str
    equipment_kind: str
    equipment_id: str | None
    equipment_name_snapshot: str | None
    performed_at: UtcDateTime
    next_due_date: date | None
    notes: str | None


# --- Academy ---


class QuizSubmission(BaseModel):
    answers: list[int] = Field(min_length=1, max_length=20)
