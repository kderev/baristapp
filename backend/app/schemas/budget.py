"""Pydantic schemas for the Coffee Budget module."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_time import UtcDateTime

ExpenseCategory = Literal[
    "coffee_beans",
    "machine",
    "grinder",
    "accessory",
    "maintenance",
    "consumables",
    "milk_ingredients",
    "other",
]


class BudgetExpenseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: ExpenseCategory = "other"
    price: float = Field(ge=0, le=100000)
    currency: str = Field(default="EUR", min_length=3, max_length=8)
    quantity: float = Field(default=1.0, gt=0, le=100000)
    unit: str | None = Field(default=None, max_length=32)
    purchase_date: date
    vendor: str | None = Field(default=None, max_length=160)
    notes: str | None = Field(default=None, max_length=4000)
    receipt_photo_id: str | None = Field(default=None, max_length=36)
    coffee_bag_id: str | None = Field(default=None, max_length=36)
    machine_id: str | None = Field(default=None, max_length=36)
    grinder_id: str | None = Field(default=None, max_length=36)
    accessory_id: str | None = Field(default=None, max_length=36)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)


class BudgetExpenseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    category: ExpenseCategory | None = None
    price: float | None = Field(default=None, ge=0, le=100000)
    currency: str | None = Field(default=None, min_length=3, max_length=8)
    quantity: float | None = Field(default=None, gt=0, le=100000)
    unit: str | None = Field(default=None, max_length=32)
    purchase_date: date | None = None
    vendor: str | None = Field(default=None, max_length=160)
    notes: str | None = Field(default=None, max_length=4000)
    receipt_photo_id: str | None = Field(default=None, max_length=36)
    amortization_shots: int | None = Field(default=None, ge=10, le=50000)


class BudgetExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str
    price: float
    currency: str
    quantity: float
    unit: str | None
    purchase_date: date
    vendor: str | None
    notes: str | None
    receipt_photo_id: str | None
    coffee_bag_id: str | None
    machine_id: str | None
    grinder_id: str | None
    accessory_id: str | None
    amortization_shots: int | None
    created_at: UtcDateTime
    updated_at: UtcDateTime


class BudgetSettingsUpdate(BaseModel):
    currency: str | None = Field(default=None, min_length=3, max_length=8)
    monthly_budget: float | None = Field(default=None, ge=0, le=100000)
    annual_budget: float | None = Field(default=None, ge=0, le=1000000)
    savings_goal: float | None = Field(default=None, ge=0, le=1000000)
    savings_goal_label: str | None = Field(default=None, max_length=160)
    include_amortization_default: bool | None = None
    default_machine_amortization_shots: int | None = Field(default=None, ge=50, le=50000)
    default_grinder_amortization_shots: int | None = Field(default=None, ge=50, le=50000)
    default_milk_cost: float | None = Field(default=None, ge=0, le=50)
    default_consumable_cost: float | None = Field(default=None, ge=0, le=50)
    cafe_prices: dict[str, float] | None = None


class BudgetSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    monthly_budget: float | None
    annual_budget: float | None
    savings_goal: float | None
    savings_goal_label: str | None
    include_amortization_default: bool
    default_machine_amortization_shots: int
    default_grinder_amortization_shots: int
    default_milk_cost: float
    default_consumable_cost: float
    cafe_prices: dict[str, float]
    updated_at: UtcDateTime


class BudgetHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    period_type: str
    period_key: str
    budget_amount: float
    currency: str
    created_at: UtcDateTime
