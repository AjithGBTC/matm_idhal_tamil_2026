from datetime import datetime
from typing import Literal, Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class MasterDropdownCreate(BaseModel):
    category: str = Field(min_length=2, max_length=60)
    code: str = Field(min_length=1, max_length=80)
    label: str = Field(min_length=1, max_length=160)
    display_order: int = Field(default=0)
    is_active: bool = Field(default=True)


class MasterDropdownUpdate(BaseModel):
    label: str | None = None
    display_order: int | None = None
    is_active: bool | None = None


class MasterDropdownOut(MasterDropdownCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class SubscriptionPlanItemCreate(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=2, max_length=80)
    price_str: str = Field(default="₹0")
    price_paise: int = Field(default=0, ge=0)
    duration_str: str = Field(default="1 Month")
    duration_days: int = Field(default=30, ge=1)
    description: str | None = None
    features: list[str] = Field(default_factory=list)
    contact_unlock_limit: int = Field(default=0, ge=0)
    interest_limit: int = Field(default=10, ge=0)
    is_popular: bool = Field(default=False)
    badge_text: str | None = Field(default="")
    is_active: bool = Field(default=True)


class SubscriptionPlanItemUpdate(BaseModel):
    name: str | None = None
    price_str: str | None = None
    price_paise: int | None = None
    duration_str: str | None = None
    duration_days: int | None = None
    description: str | None = None
    features: list[str] | None = None
    contact_unlock_limit: int | None = None
    interest_limit: int | None = None
    is_popular: bool | None = None
    badge_text: str | None = None
    is_active: bool | None = None


class SubscriptionPlanItemOut(SubscriptionPlanItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class SingleProfileUnlockRequest(BaseModel):
    buyer_profile_id: int = Field(gt=0)
    target_profile_id: int = Field(gt=0)
    amount_paise: int = Field(default=49900, ge=0)
    payment_reference: str = Field(min_length=3, max_length=100)


class ProfileUnlockPurchaseOut(SingleProfileUnlockRequest):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: datetime


class MatrimonyEventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    category: str = Field(min_length=2, max_length=80)
    description: str | None = None
    event_date: str = Field(min_length=4, max_length=40)
    event_time: str = Field(min_length=2, max_length=40)
    venue: str = Field(min_length=2, max_length=180)
    district: str = Field(min_length=2, max_length=100)
    image_url: str | None = None
    entry_fee: float = Field(default=0.0, ge=0.0)
    is_active: bool = Field(default=True)


class MatrimonyEventOut(MatrimonyEventCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class AstrologerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    title: str = Field(min_length=2, max_length=180)
    experience_years: int = Field(default=5, ge=0)
    languages: list[str] = Field(default_factory=list)
    rating: float = Field(default=4.8, ge=0.0, le=5.0)
    review_count: int = Field(default=10, ge=0)
    fee_per_consultation: float = Field(default=350.0, ge=0.0)
    photo_url: str | None = None
    available_slots: list[str] = Field(default_factory=list)
    is_active: bool = Field(default=True)


class AstrologerOut(AstrologerCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ProfileCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    matrimony_id: str | None = Field(default=None, max_length=32)
    gender: str | None = Field(default="Bride", max_length=32)
    email: str | None = Field(default=None, max_length=254)
    mobile: str | None = Field(default=None, max_length=24)
    age: int | None = Field(default=None, ge=18, le=100)
    height_cm: int | None = Field(default=None, ge=100, le=250)
    weight: str | None = Field(default="58 kg", max_length=32)
    marital_status: str | None = Field(default="Never Married", max_length=40)
    mother_tongue: str | None = Field(default="Tamil", max_length=40)
    profile_created_by: str | None = Field(default="Self", max_length=40)

    # Religion & Community
    religion: str | None = Field(default="Hindu", max_length=80)
    community: str | None = Field(default=None, max_length=100)
    sub_community: str | None = Field(default=None, max_length=100)
    caste: str | None = Field(default=None, max_length=100)
    native_district: str | None = Field(default=None, max_length=100)

    # Education & Career
    education: str | None = Field(default=None, max_length=160)
    college: str | None = Field(default=None, max_length=160)
    profession: str | None = Field(default=None, max_length=160)
    company: str | None = Field(default=None, max_length=160)
    employment_type: str | None = Field(default="Full Time", max_length=60)
    work_location: str | None = Field(default=None, max_length=120)
    annual_income: str | None = Field(default=None, max_length=80)
    income_paise: int | None = Field(default=None, ge=0)

    # Location
    country: str | None = Field(default="India", max_length=80)
    state: str | None = Field(default="Tamil Nadu", max_length=80)
    district: str | None = Field(default=None, max_length=100)
    taluk: str | None = Field(default=None, max_length=100)
    native_place: str | None = Field(default=None, max_length=120)
    current_location: str | None = Field(default=None, max_length=160)
    city: str | None = Field(default=None, max_length=100)

    # Family
    father_name: str | None = Field(default=None, max_length=160)
    father_occupation: str | None = Field(default=None, max_length=160)
    mother_name: str | None = Field(default=None, max_length=160)
    mother_occupation: str | None = Field(default=None, max_length=160)
    brothers_count: int | None = Field(default=0, ge=0)
    sisters_count: int | None = Field(default=0, ge=0)
    family_type: str | None = Field(default="Nuclear Family", max_length=60)
    family_status: str | None = Field(default="Upper Middle Class", max_length=60)
    family_values: str | None = Field(default="Traditional", max_length=60)

    # Lifestyle
    food_habits: str | None = Field(default="Vegetarian", max_length=60)
    smoking_habits: str | None = Field(default="No", max_length=32)
    drinking_habits: str | None = Field(default="No", max_length=32)
    hobbies: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    lifestyle: dict = Field(default_factory=dict)
    about_me: str | None = None
    partner_expectations: str | None = None

    # Media
    profile_photo: str | None = Field(default=None, max_length=512)
    photos_list: list[str] = Field(default_factory=list)
    primary_photo_index: int | None = Field(default=0, ge=0)
    photo_privacy: str | None = Field(default="Public", max_length=40)

    # Horoscope
    rasi: str | None = Field(default=None, max_length=80)
    nakshatra: str | None = Field(default=None, max_length=80)
    padham: str | None = Field(default="1st Padham", max_length=40)
    lagnam: str | None = Field(default=None, max_length=80)
    dosham: str | None = Field(default="No Dosham", max_length=120)
    birth_time: str | None = Field(default=None, max_length=40)
    birth_place: str | None = Field(default=None, max_length=120)
    jathagam_image_url: str | None = Field(default=None, max_length=512)
    horoscope_pdf_url: str | None = Field(default=None, max_length=512)
    horoscope: dict = Field(default_factory=dict)
    privacy: dict = Field(default_factory=lambda: {"blur_photo": False, "hide_contact_details": True})


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=160)
    gender: str | None = None
    email: str | None = None
    mobile: str | None = None
    age: int | None = None
    height_cm: int | None = None
    weight: str | None = None
    marital_status: str | None = None
    religion: str | None = None
    community: str | None = None
    sub_community: str | None = None
    caste: str | None = None
    native_district: str | None = None
    education: str | None = None
    college: str | None = None
    profession: str | None = None
    company: str | None = None
    employment_type: str | None = None
    work_location: str | None = None
    annual_income: str | None = None
    country: str | None = None
    state: str | None = None
    district: str | None = None
    taluk: str | None = None
    native_place: str | None = None
    current_location: str | None = None
    city: str | None = None
    father_name: str | None = None
    father_occupation: str | None = None
    mother_name: str | None = None
    mother_occupation: str | None = None
    brothers_count: int | None = None
    sisters_count: int | None = None
    family_type: str | None = None
    family_status: str | None = None
    family_values: str | None = None
    food_habits: str | None = None
    smoking_habits: str | None = None
    drinking_habits: str | None = None
    hobbies: list[str] | None = None
    interests: list[str] | None = None
    about_me: str | None = None
    partner_expectations: str | None = None
    profile_photo: str | None = None
    photos_list: list[str] | None = None
    photo_privacy: str | None = None
    rasi: str | None = None
    nakshatra: str | None = None
    padham: str | None = None
    lagnam: str | None = None
    dosham: str | None = None
    birth_time: str | None = None
    birth_place: str | None = None
    jathagam_image_url: str | None = None
    horoscope_pdf_url: str | None = None
    is_active: bool | None = None
    is_verified: bool | None = None
    is_premium: bool | None = None
    verification_status: str | None = None
    subscription_tier: str | None = None
    contact_views_remaining: int | None = None


class ProfileOut(ProfileCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool = True
    is_verified: bool = False
    is_premium: bool = False
    verification_status: str = "pending"
    subscription_tier: str = "free"
    contact_views_remaining: int = 0
    compatibility_percentage: int | None = 85
    profile_completion_percentage: int | None = 90
    profile_views_count: int | None = 0
    interest_received_count: int | None = 0
    created_at: datetime
    updated_at: datetime


class PhotoCreate(BaseModel):
    storage_key: str = Field(min_length=1, max_length=512)


class PhotoReview(BaseModel):
    reason: str | None = Field(default=None, max_length=1000)


class MatchFilters(BaseModel):
    gender: str | None = None
    age_min: int | None = Field(default=None, ge=18, le=100)
    age_max: int | None = Field(default=None, ge=18, le=100)
    religion: str | None = None
    caste: str | None = None
    district: str | None = None
    education: str | None = None
    profession: str | None = None
    marital_status: str | None = None
    annual_income: str | None = None
    rasi: str | None = None
    nakshatra: str | None = None
    verification_status: str | None = None
    subscription_tier: str | None = None
    is_verified: bool | None = None
    is_premium: bool | None = None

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
    plan_type: str = Field(min_length=2, max_length=32)
    duration_days: int = Field(gt=0, le=3650)
    contact_views: int = Field(default=0, ge=0)
