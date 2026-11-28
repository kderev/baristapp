"""Dashboard Today response schemas strictly grounded in persisted user data."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field

from app.schemas.dial_in import BaristaRecommendation
from app.schemas.extraction import ExtractionResponse


class ActiveCoffeeSummary(BaseModel):
    coffee_id: str
    name: str
    roaster: str | None
    origin_country: str | None
    photo_id: str | None
    active_bag_id: str | None
    roast_date: date | None
    days_since_roast: int | None
    initial_weight_g: float | None
    remaining_weight_g: float | None
    estimated_remaining_shots: int | None
    extraction_count: int


class ProgressSummary(BaseModel):
    total_extractions: int
    extractions_last_7_days: int
    total_coffees: int
    avg_rating_last_7_days: float | None
    avg_rating_overall: float | None


class DashboardTodayResponse(BaseModel):
    display_name: str | None
    onboarding_completed: bool
    has_equipment: bool
    has_coffees: bool
    has_extractions: bool
    active_coffee: ActiveCoffeeSummary | None = None
    last_extraction: ExtractionResponse | None = None
    best_extraction_for_active_coffee: ExtractionResponse | None = None
    reference_extraction_for_active_coffee: ExtractionResponse | None = None
    recent_extractions: list[ExtractionResponse] = Field(default_factory=list)
    progress: ProgressSummary
    # Factual context note only derived from real logged data (never invented when no extractions exist)
    factual_note_key: str | None = None
    factual_note_params: dict[str, str | int | float] = Field(default_factory=dict)
    today_recommendation: BaristaRecommendation | None = None
    active_dial_in_session_id: str | None = None
