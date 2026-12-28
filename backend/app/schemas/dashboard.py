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
    advertised_notes: list[str] = Field(default_factory=list)
    active_bag_id: str | None
    roast_date: date | None
    days_since_roast: int | None
    initial_weight_g: float | None
    remaining_weight_g: float | None
    estimated_remaining_shots: int | None
    extraction_count: int
    bag_price: float | None = None
    bag_currency: str | None = None
    price_per_kg: float | None = None
    estimated_cup_cost: float | None = None


class ProgressSummary(BaseModel):
    total_extractions: int
    extractions_last_7_days: int
    total_coffees: int
    avg_rating_last_7_days: float | None
    avg_rating_overall: float | None


class BudgetDashboardSummary(BaseModel):
    currency: str = "EUR"
    month_spend: float = 0.0
    monthly_budget: float | None = None
    monthly_remaining: float | None = None
    avg_cup_cost: float | None = None
    all_time_savings: float = 0.0


class PassportDashboardSummary(BaseModel):
    discovered_count: int = 0
    total_countries: int = 25
    global_progress_pct: float = 0.0
    latest_country_code: str | None = None
    latest_country_name: str | None = None
    latest_country_flag: str | None = None
    latest_discovered_at: str | None = None


class AcademyDashboardSummary(BaseModel):
    completed_lessons: int = 0
    total_lessons: int = 40
    total_xp: int = 0
    rank_title: str = ""
    due_reviews_count: int = 0
    next_lesson_slug: str | None = None
    next_lesson_title: str | None = None
    next_lesson_level: int | None = None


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
    budget_summary: BudgetDashboardSummary | None = None
    passport_summary: PassportDashboardSummary | None = None
    academy_summary: AcademyDashboardSummary | None = None
