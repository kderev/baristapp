"""Extraction journal, tasting evaluation, and aroma wheel schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_time import UtcDateTime

BrewMethod = Literal[
    "espresso",
    "ristretto",
    "lungo",
    "americano",
    "v60",
    "aeropress",
    "chemex",
    "french_press",
    "moka",
    "cold_brew",
    "other",
]
TimerConvention = Literal["pump_start", "first_drop", "preinfusion_end", "custom"]
PuckPrepQuality = Literal["poor", "average", "good", "excellent"]
AcidityQuality = Literal["pleasant_fruity", "balanced", "unpleasant_sharp"]
BitternessQuality = Literal["pleasant_cocoa", "balanced", "excessive_harsh"]
MouthfeelType = Literal["watery", "silky", "creamy", "syrupy", "astringent_dry"]
AromaCategory = Literal[
    "citrus",
    "red_fruits",
    "tropical_fruits",
    "stone_fruits",
    "floral",
    "chocolate",
    "nutty",
    "caramel",
    "spices",
    "fermented",
    "vegetal",
    "roasted",
]


class TastingAromaInput(BaseModel):
    category: AromaCategory
    descriptor: str = Field(min_length=1, max_length=80)
    intensity: int = Field(default=2, ge=1, le=3)


class TastingAromaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    category: str
    descriptor: str
    intensity: int


class TastingEvaluationInput(BaseModel):
    overall_rating: float | None = Field(default=None, ge=0, le=10)
    acidity: int | None = Field(default=None, ge=1, le=5)
    acidity_quality: AcidityQuality | None = None
    bitterness: int | None = Field(default=None, ge=1, le=5)
    bitterness_quality: BitternessQuality | None = None
    sweetness: int | None = Field(default=None, ge=1, le=5)
    body: int | None = Field(default=None, ge=1, le=5)
    mouthfeel: MouthfeelType | None = None
    astringency: int | None = Field(default=None, ge=1, le=5)
    balance: int | None = Field(default=None, ge=1, le=5)
    finish_length: int | None = Field(default=None, ge=1, le=5)
    intensity: int | None = Field(default=None, ge=1, le=5)
    tasting_notes: str | None = Field(default=None, max_length=3000)
    aromas: list[TastingAromaInput] = Field(default_factory=list, max_length=30)


class TastingEvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    extraction_id: str
    overall_rating: float | None
    acidity: int | None
    acidity_quality: str | None
    bitterness: int | None
    bitterness_quality: str | None
    sweetness: int | None
    body: int | None
    mouthfeel: str | None
    astringency: int | None
    balance: int | None
    finish_length: int | None
    intensity: int | None
    tasting_notes: str | None
    aromas: list[TastingAromaResponse] = Field(default_factory=list)


class ExtractionCreate(BaseModel):
    client_id: str | None = Field(default=None, min_length=1, max_length=128)
    extracted_at: UtcDateTime | None = None
    coffee_id: str | None = Field(default=None, max_length=36)
    coffee_bag_id: str | None = Field(default=None, max_length=36)
    machine_id: str | None = Field(default=None, max_length=36)
    grinder_id: str | None = Field(default=None, max_length=36)
    method: BrewMethod = "espresso"
    grind_setting: str | None = Field(default=None, max_length=64)
    dose_g: float | None = Field(default=None, ge=0, le=500)
    yield_g: float | None = Field(default=None, ge=0, le=5000)
    duration_s: float | None = Field(default=None, ge=0, le=86400)
    timer_convention: TimerConvention = "pump_start"
    preinfusion_s: float | None = Field(default=None, ge=0, le=300)
    temperature_label: str | None = Field(default=None, max_length=48)
    pressure_bar: float | None = Field(default=None, ge=0, le=20)
    basket_type: str | None = Field(default=None, max_length=80)
    water_type: str | None = Field(default=None, max_length=120)
    puck_prep_quality: PuckPrepQuality | None = None
    notes: str | None = Field(default=None, max_length=4000)
    photo_id: str | None = Field(default=None, max_length=36)
    is_favorite: bool = False
    is_reference: bool = False
    drink_type: str | None = Field(default=None, max_length=48)
    extra_ingredients_cost: float | None = Field(default=None, ge=0, le=500)
    consumables_cost: float | None = Field(default=None, ge=0, le=500)
    academy_exercise_id: str | None = Field(default=None, max_length=120)
    accessory_ids: list[str] = Field(default_factory=list, max_length=30)
    tasting: TastingEvaluationInput | None = None


class ExtractionUpdate(BaseModel):
    extracted_at: UtcDateTime | None = None
    coffee_id: str | None = Field(default=None, max_length=36)
    coffee_bag_id: str | None = Field(default=None, max_length=36)
    machine_id: str | None = Field(default=None, max_length=36)
    grinder_id: str | None = Field(default=None, max_length=36)
    method: BrewMethod | None = None
    grind_setting: str | None = Field(default=None, max_length=64)
    dose_g: float | None = Field(default=None, ge=0, le=500)
    yield_g: float | None = Field(default=None, ge=0, le=5000)
    duration_s: float | None = Field(default=None, ge=0, le=86400)
    timer_convention: TimerConvention | None = None
    preinfusion_s: float | None = Field(default=None, ge=0, le=300)
    temperature_label: str | None = Field(default=None, max_length=48)
    pressure_bar: float | None = Field(default=None, ge=0, le=20)
    basket_type: str | None = Field(default=None, max_length=80)
    water_type: str | None = Field(default=None, max_length=120)
    puck_prep_quality: PuckPrepQuality | None = None
    notes: str | None = Field(default=None, max_length=4000)
    photo_id: str | None = Field(default=None, max_length=36)
    is_favorite: bool | None = None
    is_reference: bool | None = None
    drink_type: str | None = Field(default=None, max_length=48)
    extra_ingredients_cost: float | None = Field(default=None, ge=0, le=500)
    consumables_cost: float | None = Field(default=None, ge=0, le=500)
    academy_exercise_id: str | None = Field(default=None, max_length=120)
    accessory_ids: list[str] | None = Field(default=None, max_length=30)
    tasting: TastingEvaluationInput | None = None


class ExtractionAccessoryResponse(BaseModel):
    accessory_id: str | None
    accessory_name_snapshot: str


class ExtractionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    extracted_at: UtcDateTime
    coffee_id: str | None
    coffee_bag_id: str | None
    machine_id: str | None
    grinder_id: str | None
    coffee_name_snapshot: str | None
    machine_name_snapshot: str | None
    grinder_name_snapshot: str | None
    grinder_unit_snapshot: str | None
    method: str
    grind_setting: str | None
    dose_g: float | None
    yield_g: float | None
    duration_s: float | None
    timer_convention: str
    preinfusion_s: float | None
    temperature_label: str | None
    pressure_bar: float | None
    basket_type: str | None
    water_type: str | None = None
    puck_prep_quality: str | None
    notes: str | None
    photo_id: str | None
    is_favorite: bool
    is_reference: bool
    brew_ratio: float | None
    avg_flow_rate_g_s: float | None
    estimated_cost: float | None
    estimated_cost_currency: str | None
    drink_type: str | None = None
    extra_ingredients_cost: float | None = None
    consumables_cost: float | None = None
    direct_cost: float | None = None
    full_cost: float | None = None
    academy_exercise_id: str | None = None
    accessories: list[ExtractionAccessoryResponse] = Field(default_factory=list)
    tasting: TastingEvaluationResponse | None = None
    created_at: UtcDateTime
    updated_at: UtcDateTime


class ExtractionPrefillResponse(BaseModel):
    source: Literal["last_coffee_extraction", "last_extraction", "defaults"]
    coffee_id: str | None = None
    coffee_bag_id: str | None = None
    machine_id: str | None = None
    grinder_id: str | None = None
    grind_setting: str | None = None
    dose_g: float | None = None
    yield_g: float | None = None
    method: str = "espresso"
    temperature_label: str | None = None
    basket_type: str | None = None
    water_type: str | None = None
    timer_convention: str = "pump_start"
    accessory_ids: list[str] = Field(default_factory=list)
