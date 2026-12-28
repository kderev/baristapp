"""Equipment schemas for machines, grinders, and accessories."""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common_time import UtcDateTime

MachineType = Literal["espresso_semi_auto", "espresso_manual", "espresso_auto", "filter", "other"]
GrinderType = Literal["manual", "electric_single_dose", "electric_hopper", "integrated"]
BurrType = Literal["conical", "flat", "other"]
AdjustmentType = Literal["stepped", "stepless"]
AccessoryCategory = Literal[
    "scale",
    "tamper",
    "wdt",
    "distributor",
    "puck_screen",
    "portafilter",
    "basket",
    "milk_pitcher",
    "water_filter",
    "other",
]


def _validate_http_url(value: str | None) -> str | None:
    if value is None or value == "":
        return None
    stripped = value.strip()
    if not (stripped.startswith(("http://", "https://"))):
        raise ValueError("URL must start with http:// or https://")
    return stripped


class MachineCreate(BaseModel):
    brand: str = Field(min_length=1, max_length=120)
    model: str = Field(min_length=1, max_length=160)
    machine_type: MachineType = "espresso_semi_auto"
    portafilter_diameter_mm: int | None = Field(default=None, ge=30, le=100)
    compatible_baskets: list[str] = Field(default_factory=list, max_length=20)
    available_settings: dict[str, Any] = Field(default_factory=dict)
    temperature_options: list[str] = Field(default_factory=list, max_length=20)
    has_preinfusion: bool | None = None
    purchase_date: date | None = None
    purchase_price: float | None = Field(default=None, ge=0, le=100000)
    purchase_currency: str = Field(default="EUR", min_length=3, max_length=8)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)
    photo_id: str | None = Field(default=None, max_length=36)
    official_docs_url: str | None = Field(default=None, max_length=500)
    technical_notes: str | None = Field(default=None, max_length=4000)
    is_default: bool = False

    @field_validator("official_docs_url")
    @classmethod
    def check_docs_url(cls, v: str | None) -> str | None:
        return _validate_http_url(v)


class MachineUpdate(BaseModel):
    brand: str | None = Field(default=None, min_length=1, max_length=120)
    model: str | None = Field(default=None, min_length=1, max_length=160)
    machine_type: MachineType | None = None
    portafilter_diameter_mm: int | None = Field(default=None, ge=30, le=100)
    compatible_baskets: list[str] | None = Field(default=None, max_length=20)
    available_settings: dict[str, Any] | None = None
    temperature_options: list[str] | None = Field(default=None, max_length=20)
    has_preinfusion: bool | None = None
    purchase_date: date | None = None
    purchase_price: float | None = Field(default=None, ge=0, le=100000)
    purchase_currency: str | None = Field(default=None, min_length=3, max_length=8)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)
    photo_id: str | None = Field(default=None, max_length=36)
    official_docs_url: str | None = Field(default=None, max_length=500)
    technical_notes: str | None = Field(default=None, max_length=4000)
    is_default: bool | None = None
    is_archived: bool | None = None

    @field_validator("official_docs_url")
    @classmethod
    def check_docs_url(cls, v: str | None) -> str | None:
        return _validate_http_url(v)


class MachineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    brand: str
    model: str
    machine_type: str
    portafilter_diameter_mm: int | None
    compatible_baskets: list[str]
    available_settings: dict[str, Any]
    temperature_options: list[str]
    has_preinfusion: bool | None
    purchase_date: date | None
    purchase_price: float | None = None
    purchase_currency: str = "EUR"
    amortization_shots: int | None = None
    photo_id: str | None
    official_docs_url: str | None
    technical_notes: str | None
    is_default: bool
    is_archived: bool
    created_at: UtcDateTime
    updated_at: UtcDateTime


class GrinderCreate(BaseModel):
    brand: str = Field(min_length=1, max_length=120)
    model: str = Field(min_length=1, max_length=160)
    grinder_type: GrinderType = "manual"
    burr_type: BurrType | None = None
    burr_diameter_mm: float | None = Field(default=None, gt=0, le=200)
    adjustment_type: AdjustmentType | None = None
    adjustment_unit: str | None = Field(default=None, max_length=48)
    zero_point_reference: str | None = Field(default=None, max_length=160)
    purchase_date: date | None = None
    purchase_price: float | None = Field(default=None, ge=0, le=100000)
    purchase_currency: str = Field(default="EUR", min_length=3, max_length=8)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)
    photo_id: str | None = Field(default=None, max_length=36)
    notes: str | None = Field(default=None, max_length=4000)
    is_default: bool = False


class GrinderUpdate(BaseModel):
    brand: str | None = Field(default=None, min_length=1, max_length=120)
    model: str | None = Field(default=None, min_length=1, max_length=160)
    grinder_type: GrinderType | None = None
    burr_type: BurrType | None = None
    burr_diameter_mm: float | None = Field(default=None, gt=0, le=200)
    adjustment_type: AdjustmentType | None = None
    adjustment_unit: str | None = Field(default=None, max_length=48)
    zero_point_reference: str | None = Field(default=None, max_length=160)
    purchase_date: date | None = None
    purchase_price: float | None = Field(default=None, ge=0, le=100000)
    purchase_currency: str | None = Field(default=None, min_length=3, max_length=8)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)
    photo_id: str | None = Field(default=None, max_length=36)
    notes: str | None = Field(default=None, max_length=4000)
    is_default: bool | None = None
    is_archived: bool | None = None


class GrinderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    brand: str
    model: str
    grinder_type: str
    burr_type: str | None
    burr_diameter_mm: float | None
    adjustment_type: str | None
    adjustment_unit: str | None
    zero_point_reference: str | None
    purchase_date: date | None
    purchase_price: float | None = None
    purchase_currency: str = "EUR"
    amortization_shots: int | None = None
    photo_id: str | None
    notes: str | None
    is_default: bool
    is_archived: bool
    created_at: UtcDateTime
    updated_at: UtcDateTime


class AccessoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    category: AccessoryCategory = "other"
    brand: str | None = Field(default=None, max_length=120)
    model: str | None = Field(default=None, max_length=160)
    specs: str | None = Field(default=None, max_length=2000)
    purchase_date: date | None = None
    purchase_price: float | None = Field(default=None, ge=0, le=100000)
    purchase_currency: str = Field(default="EUR", min_length=3, max_length=8)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)


class AccessoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    category: AccessoryCategory | None = None
    brand: str | None = Field(default=None, max_length=120)
    model: str | None = Field(default=None, max_length=160)
    specs: str | None = Field(default=None, max_length=2000)
    purchase_date: date | None = None
    purchase_price: float | None = Field(default=None, ge=0, le=100000)
    purchase_currency: str | None = Field(default=None, min_length=3, max_length=8)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)
    is_archived: bool | None = None


class AccessoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str
    brand: str | None
    model: str | None
    specs: str | None
    purchase_date: date | None = None
    purchase_price: float | None = None
    purchase_currency: str = "EUR"
    amortization_shots: int | None = None
    is_archived: bool
    created_at: UtcDateTime
    updated_at: UtcDateTime
