"""Pydantic schemas for deterministic barista recommendations and dial-in sessions."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_time import UtcDateTime
from app.schemas.extraction import BrewMethod, ExtractionCreate, ExtractionResponse

RecommendationConfidence = Literal["low", "medium", "high"]
AdjustmentVariable = Literal[
    "grind_between",
    "steep_longer",
    "steep_shorter",
    "grind_finer",
    "grind_coarser",
    "yield_longer",
    "yield_shorter",
    "puck_prep",
    "temperature_up",
    "temperature_down",
    "keep_recipe",
    "log_tasting",
]
DialInStatus = Literal["active", "paused", "completed"]


class BaristaRecommendation(BaseModel):
    """Structured deterministic recommendation (100% rule-based, zero external AI required)."""

    engine: Literal["deterministic_rules_v1"] = "deterministic_rules_v1"
    confidence: RecommendationConfidence
    variable_to_change: AdjustmentVariable
    observed: str
    why: str
    action: str
    keep_constant: list[str] = Field(default_factory=list)
    expected_result: str
    how_to_evaluate: str
    next_target: str | None = None
    context_note: str | None = None
    missing_info: list[str] = Field(default_factory=list)


class DialInSessionCreate(BaseModel):
    coffee_id: str | None = Field(default=None, max_length=36)
    coffee_bag_id: str | None = Field(default=None, max_length=36)
    machine_id: str | None = Field(default=None, max_length=36)
    grinder_id: str | None = Field(default=None, max_length=36)
    method: BrewMethod = "espresso"
    goal_notes: str | None = Field(default=None, max_length=1500)
    starting_dose_g: float | None = Field(default=None, gt=0, le=500)
    starting_yield_g: float | None = Field(default=None, gt=0, le=5000)
    starting_grind_setting: str | None = Field(default=None, max_length=64)


class DialInSessionUpdate(BaseModel):
    status: DialInStatus | None = None
    goal_notes: str | None = Field(default=None, max_length=1500)
    reference_extraction_id: str | None = Field(default=None, max_length=36)


class DialInStepCreate(BaseModel):
    variable_changed: str | None = Field(default=None, max_length=64)
    change_notes: str | None = Field(default=None, max_length=1500)
    extraction: ExtractionCreate


class DialInStepResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    step_number: int
    extraction_id: str | None
    variable_changed: str | None
    change_notes: str | None
    extraction: ExtractionResponse | None = None
    recommendation: BaristaRecommendation | None = None
    created_at: UtcDateTime


class DialInSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    coffee_id: str | None
    coffee_bag_id: str | None
    machine_id: str | None
    grinder_id: str | None
    coffee_name_snapshot: str | None
    method: str
    status: str
    goal_notes: str | None
    starting_dose_g: float | None
    starting_yield_g: float | None
    starting_grind_setting: str | None
    reference_extraction_id: str | None
    started_at: UtcDateTime
    completed_at: UtcDateTime | None
    steps: list[DialInStepResponse] = Field(default_factory=list)
    latest_recommendation: BaristaRecommendation | None = None
    created_at: UtcDateTime
    updated_at: UtcDateTime
