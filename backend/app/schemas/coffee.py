"""Coffee catalog and coffee bag/lot schemas."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common_time import UtcDateTime

CoffeeStatus = Literal["in_stock", "active", "finished", "wishlist"]
BagStatus = Literal["unopened", "active", "finished"]
RoastLevel = Literal["light", "light_medium", "medium", "medium_dark", "dark"]


def _validate_roaster_url(value: str | None) -> str | None:
    if value is None or value == "":
        return None
    stripped = value.strip()
    if not (stripped.startswith(("http://", "https://"))):
        raise ValueError("URL must start with http:// or https://")
    return stripped


class CoffeeBagCreate(BaseModel):
    roast_date: date | None = None
    purchase_date: date | None = None
    opened_date: date | None = None
    initial_weight_g: float | None = Field(default=None, gt=0, le=50000)
    remaining_weight_g: float | None = Field(default=None, ge=0, le=50000)
    price: float | None = Field(default=None, ge=0, le=100000)
    currency: str = Field(default="EUR", min_length=3, max_length=8)
    status: BagStatus = "active"
    lot_notes: str | None = Field(default=None, max_length=2000)


class CoffeeBagUpdate(BaseModel):
    roast_date: date | None = None
    purchase_date: date | None = None
    opened_date: date | None = None
    finished_date: date | None = None
    initial_weight_g: float | None = Field(default=None, gt=0, le=50000)
    remaining_weight_g: float | None = Field(default=None, ge=0, le=50000)
    price: float | None = Field(default=None, ge=0, le=100000)
    currency: str | None = Field(default=None, min_length=3, max_length=8)
    status: BagStatus | None = None
    lot_notes: str | None = Field(default=None, max_length=2000)


class CoffeeBagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    coffee_id: str
    roast_date: date | None
    purchase_date: date | None
    opened_date: date | None
    finished_date: date | None
    initial_weight_g: float | None
    remaining_weight_g: float | None
    price: float | None
    currency: str
    status: str
    lot_notes: str | None
    days_since_roast: int | None = None
    estimated_remaining_cost: float | None = None
    extraction_count: int = 0
    created_at: UtcDateTime
    updated_at: UtcDateTime


class CoffeeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    roaster: str | None = Field(default=None, max_length=160)
    roaster_country: str | None = Field(default=None, max_length=120)
    origin_country: str | None = Field(default=None, max_length=120)
    region: str | None = Field(default=None, max_length=160)
    farm_or_producer: str | None = Field(default=None, max_length=160)
    varietal: str | None = Field(default=None, max_length=160)
    altitude: str | None = Field(default=None, max_length=80)
    process: str | None = Field(default=None, max_length=120)
    roast_level: RoastLevel | None = None
    advertised_notes: list[str] = Field(default_factory=list, max_length=30)
    perceived_notes: list[str] = Field(default_factory=list, max_length=30)
    status: CoffeeStatus = "in_stock"
    is_favorite: bool = False
    personal_rating: float | None = Field(default=None, ge=0, le=10)
    comments: str | None = Field(default=None, max_length=4000)
    roaster_url: str | None = Field(default=None, max_length=500)
    photo_id: str | None = Field(default=None, max_length=36)
    # Optional initial bag created atomically when registering a coffee
    initial_bag: CoffeeBagCreate | None = None

    @field_validator("roaster_url")
    @classmethod
    def check_roaster_url(cls, v: str | None) -> str | None:
        return _validate_roaster_url(v)


class CoffeeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    roaster: str | None = Field(default=None, max_length=160)
    roaster_country: str | None = Field(default=None, max_length=120)
    origin_country: str | None = Field(default=None, max_length=120)
    region: str | None = Field(default=None, max_length=160)
    farm_or_producer: str | None = Field(default=None, max_length=160)
    varietal: str | None = Field(default=None, max_length=160)
    altitude: str | None = Field(default=None, max_length=80)
    process: str | None = Field(default=None, max_length=120)
    roast_level: RoastLevel | None = None
    advertised_notes: list[str] | None = Field(default=None, max_length=30)
    perceived_notes: list[str] | None = Field(default=None, max_length=30)
    status: CoffeeStatus | None = None
    is_favorite: bool | None = None
    personal_rating: float | None = Field(default=None, ge=0, le=10)
    comments: str | None = Field(default=None, max_length=4000)
    roaster_url: str | None = Field(default=None, max_length=500)
    photo_id: str | None = Field(default=None, max_length=36)

    @field_validator("roaster_url")
    @classmethod
    def check_roaster_url(cls, v: str | None) -> str | None:
        return _validate_roaster_url(v)


class CoffeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    roaster: str | None
    roaster_country: str | None = None
    origin_country: str | None
    region: str | None
    farm_or_producer: str | None
    varietal: str | None
    altitude: str | None
    process: str | None
    roast_level: str | None
    advertised_notes: list[str]
    perceived_notes: list[str]
    status: str
    is_favorite: bool
    personal_rating: float | None
    comments: str | None
    roaster_url: str | None
    photo_id: str | None
    bags: list[CoffeeBagResponse] = Field(default_factory=list)
    extraction_count: int = 0
    avg_rating: float | None = None
    best_rating: float | None = None
    total_remaining_g: float | None = None
    created_at: UtcDateTime
    updated_at: UtcDateTime
