from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


class ProfileCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: str | None = Field(default=None, max_length=254)
    mobile: str | None = Field(default=None, max_length=24)
    age: int | None = Field(default=None, ge=18, le=100)
    height_cm: int | None = Field(default=None, ge=100, le=250)
    religion: str | None = Field(default=None, max_length=80)
    caste: str | None = Field(default=None, max_length=100)
    education: str | None = Field(default=None, max_length=160)
    profession: str | None = Field(default=None, max_length=160)
    income_paise: int | None = Field(default=None, ge=0)
    city: str | None = Field(default=None, max_length=100)
    lifestyle: dict = Field(default_factory=dict)
    horoscope: dict = Field(default_factory=dict)
    privacy: dict = Field(default_factory=lambda: {"blur_photo": False, "hide_contact_details": True})


class ProfileUpdate(ProfileCreate):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)


class ProfileOut(ProfileCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool
    is_verified: bool
    verification_status: str
    subscription_tier: str
    contact_views_remaining: int
    created_at: datetime


class PhotoCreate(BaseModel):
    storage_key: str = Field(min_length=1, max_length=512)


class PhotoReview(BaseModel):
    reason: str | None = Field(default=None, max_length=1000)


class MatchFilters(BaseModel):
    age_min: int | None = Field(default=None, ge=18, le=100)
    age_max: int | None = Field(default=None, ge=18, le=100)
    religion: str | None = None
    profession: str | None = None
    city: str | None = None
    is_verified: bool | None = None

    @model_validator(mode="after")
    def valid_range(self):
        if self.age_min is not None and self.age_max is not None and self.age_min > self.age_max:
            raise ValueError("age_min must not exceed age_max")
        return self


class InteractionCreate(BaseModel):
    to_profile_id: int = Field(gt=0)
    kind: Literal["interest", "shortlist", "block"]


class InteractionDecision(BaseModel):
    status: Literal["accepted", "rejected"]


class PushNotification(BaseModel):
    target_profile_ids: list[int] = Field(min_length=1, max_length=10_000)
    title: str = Field(min_length=1, max_length=120)
    body: str = Field(min_length=1, max_length=1000)
    deep_link: str | None = Field(default=None, max_length=512)
    confirmed: bool = False


class SubscriptionGrant(BaseModel):
    plan_type: Literal["free", "gold", "platinum"]
    duration_days: int = Field(gt=0, le=3650)
    contact_views: int = Field(default=0, ge=0)
