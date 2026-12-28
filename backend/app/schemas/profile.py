"""Profile and onboarding schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common_time import UtcDateTime

ExperienceLevel = Literal["beginner", "amateur", "enthusiast", "experienced"]
LocaleCode = Literal["fr", "en"]
ThemeMode = Literal["light", "dark", "system"]
TimerConvention = Literal["pump_start", "first_drop", "preinfusion_end", "custom"]


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    display_name: str | None
    experience_level: str
    goals: list[str]
    preferred_methods: list[str]
    preferred_drinks: list[str]
    aroma_preferences: list[str]
    preferred_roast_levels: list[str]
    locale: str
    theme: str
    default_timer_convention: str
    onboarding_completed: bool
    last_seen_release: str | None = None
    updated_at: UtcDateTime


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=120)
    experience_level: ExperienceLevel | None = None
    goals: list[str] | None = Field(default=None, max_length=20)
    preferred_methods: list[str] | None = Field(default=None, max_length=20)
    preferred_drinks: list[str] | None = Field(default=None, max_length=20)
    aroma_preferences: list[str] | None = Field(default=None, max_length=30)
    preferred_roast_levels: list[str] | None = Field(default=None, max_length=10)
    locale: LocaleCode | None = None
    theme: ThemeMode | None = None
    default_timer_convention: TimerConvention | None = None
    last_seen_release: str | None = Field(default=None, max_length=32)


class OnboardingMachineInput(BaseModel):
    brand: str = Field(min_length=1, max_length=120)
    model: str = Field(min_length=1, max_length=160)
    machine_type: str = Field(default="espresso_semi_auto", max_length=48)
    portafilter_diameter_mm: int | None = Field(default=None, ge=30, le=100)


class OnboardingGrinderInput(BaseModel):
    brand: str = Field(min_length=1, max_length=120)
    model: str = Field(min_length=1, max_length=160)
    grinder_type: str = Field(default="manual", max_length=48)
    adjustment_type: str | None = Field(default=None, max_length=32)
    adjustment_unit: str | None = Field(default=None, max_length=48)


class OnboardingAccessoryInput(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    category: str = Field(default="other", max_length=48)


class OnboardingRequest(BaseModel):
    display_name: str | None = Field(default=None, max_length=120)
    experience_level: ExperienceLevel = "beginner"
    goals: list[str] = Field(default_factory=list, max_length=20)
    preferred_methods: list[str] = Field(default_factory=list, max_length=20)
    preferred_drinks: list[str] = Field(default_factory=list, max_length=20)
    aroma_preferences: list[str] = Field(default_factory=list, max_length=30)
    preferred_roast_levels: list[str] = Field(default_factory=list, max_length=10)
    locale: LocaleCode | None = None
    theme: ThemeMode | None = None
    machine: OnboardingMachineInput | None = None
    grinder: OnboardingGrinderInput | None = None
    accessories: list[OnboardingAccessoryInput] = Field(default_factory=list, max_length=20)
