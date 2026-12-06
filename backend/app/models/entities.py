from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Tenant(Base):
    __tablename__ = "tenants"
    id: Mapped[int] = mapped_column(primary_key=True)
    business_name: Mapped[str] = mapped_column(String(180), nullable=False)
    owner_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True, nullable=False)
    mobile: Mapped[str] = mapped_column(String(24), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    domain: Mapped[str | None] = mapped_column(String(253), unique=True)
    status: Mapped[str] = mapped_column(String(24), default="pending", index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    admins: Mapped[list["AdminUser"]] = relationship(back_populates="tenant")
    subscriptions: Mapped[list["TenantSubscription"]] = relationship(back_populates="tenant")


class Plan(Base):
    __tablename__ = "plans"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    monthly_price_paise: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    annual_price_paise: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    trial_days: Mapped[int] = mapped_column(Integer, default=14, nullable=False)
    max_users: Mapped[int] = mapped_column(Integer, default=500, nullable=False)
    max_staff: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    max_agents: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    storage_limit_mb: Mapped[int] = mapped_column(Integer, default=5120, nullable=False)
    features: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class AdminUser(Base):
    __tablename__ = "admin_users"
    __table_args__ = (Index("ix_admin_users_tenant_email", "tenant_id", "email", unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int | None] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    permissions: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    tenant: Mapped[Tenant | None] = relationship(back_populates="admins")


class TenantSubscription(Base):
    __tablename__ = "tenant_subscriptions"
    __table_args__ = (Index("ix_tenant_subscription_scope", "tenant_id", "status"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="trial", nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    custom_price_paise: Mapped[int | None] = mapped_column(Integer)
    tenant: Mapped[Tenant] = relationship(back_populates="subscriptions")
    plan: Mapped[Plan] = relationship()


class RefreshSession(Base):
    __tablename__ = "refresh_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    admin_user_id: Mapped[int] = mapped_column(ForeignKey("admin_users.id", ondelete="CASCADE"), index=True, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (Index("ix_audit_scope_time", "tenant_id", "created_at"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("admin_users.id", ondelete="SET NULL"))
    tenant_id: Mapped[int | None] = mapped_column(ForeignKey("tenants.id", ondelete="SET NULL"), index=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    module: Mapped[str] = mapped_column(String(80), nullable=False)
    record_id: Mapped[str | None] = mapped_column(String(120))
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(45))
    user_agent: Mapped[str | None] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class MemberProfile(Base):
    """A tenant-owned mobile-app member and their searchable matrimonial profile."""
    __tablename__ = "member_profiles"
    __table_args__ = (Index("ix_member_profiles_tenant_search", "tenant_id", "is_active", "is_verified"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    matrimony_id: Mapped[str | None] = mapped_column(String(32), index=True)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    gender: Mapped[str | None] = mapped_column(String(32), default="Bride", index=True)
    email: Mapped[str | None] = mapped_column(String(254), index=True)
    mobile: Mapped[str | None] = mapped_column(String(24))
    age: Mapped[int | None] = mapped_column(Integer)
    height_cm: Mapped[int | None] = mapped_column(Integer)
    weight: Mapped[str | None] = mapped_column(String(32), default="58 kg")
    marital_status: Mapped[str | None] = mapped_column(String(40), default="Never Married", index=True)
    mother_tongue: Mapped[str | None] = mapped_column(String(40), default="Tamil")
    profile_created_by: Mapped[str | None] = mapped_column(String(40), default="Self")
    religion: Mapped[str | None] = mapped_column(String(80), index=True)
    community: Mapped[str | None] = mapped_column(String(100), index=True)
    sub_community: Mapped[str | None] = mapped_column(String(100))
    caste: Mapped[str | None] = mapped_column(String(100), index=True)
    native_district: Mapped[str | None] = mapped_column(String(100), index=True)
    education: Mapped[str | None] = mapped_column(String(160), index=True)
    college: Mapped[str | None] = mapped_column(String(160))
    profession: Mapped[str | None] = mapped_column(String(160), index=True)
    company: Mapped[str | None] = mapped_column(String(160))
    employment_type: Mapped[str | None] = mapped_column(String(60), default="Full Time")
    work_location: Mapped[str | None] = mapped_column(String(120))
    annual_income: Mapped[str | None] = mapped_column(String(80), index=True)
    income_paise: Mapped[int | None] = mapped_column(Integer)
    country: Mapped[str | None] = mapped_column(String(80), default="India")
    state: Mapped[str | None] = mapped_column(String(80), default="Tamil Nadu")
    district: Mapped[str | None] = mapped_column(String(100), index=True)
    taluk: Mapped[str | None] = mapped_column(String(100))
    native_place: Mapped[str | None] = mapped_column(String(120))
    current_location: Mapped[str | None] = mapped_column(String(160))
    city: Mapped[str | None] = mapped_column(String(100), index=True)

    # Family
    father_name: Mapped[str | None] = mapped_column(String(160))
    father_occupation: Mapped[str | None] = mapped_column(String(160))
    mother_name: Mapped[str | None] = mapped_column(String(160))
    mother_occupation: Mapped[str | None] = mapped_column(String(160))
    brothers_count: Mapped[int | None] = mapped_column(Integer, default=0)
    sisters_count: Mapped[int | None] = mapped_column(Integer, default=0)
    family_type: Mapped[str | None] = mapped_column(String(60), default="Nuclear Family")
    family_status: Mapped[str | None] = mapped_column(String(60), default="Upper Middle Class")
    family_values: Mapped[str | None] = mapped_column(String(60), default="Traditional")

    # Lifestyle
    food_habits: Mapped[str | None] = mapped_column(String(60), default="Vegetarian")
    smoking_habits: Mapped[str | None] = mapped_column(String(32), default="No")
    drinking_habits: Mapped[str | None] = mapped_column(String(32), default="No")
    hobbies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    interests: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    lifestyle: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    privacy: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {"blur_photo": False, "hide_contact_details": True},
        nullable=False,
    )
    about_me: Mapped[str | None] = mapped_column(Text)
    partner_expectations: Mapped[str | None] = mapped_column(Text)

    # Media
    profile_photo: Mapped[str | None] = mapped_column(String(512))
    photos_list: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    primary_photo_index: Mapped[int | None] = mapped_column(Integer, default=0)
    photo_privacy: Mapped[str | None] = mapped_column(String(40), default="Public")

    # Horoscope
    rasi: Mapped[str | None] = mapped_column(String(80), index=True)
    nakshatra: Mapped[str | None] = mapped_column(String(80), index=True)
    padham: Mapped[str | None] = mapped_column(String(40), default="1st Padham")
    lagnam: Mapped[str | None] = mapped_column(String(80))
    dosham: Mapped[str | None] = mapped_column(String(120), default="No Dosham")
    birth_time: Mapped[str | None] = mapped_column(String(40))
    birth_place: Mapped[str | None] = mapped_column(String(120))
    jathagam_image_url: Mapped[str | None] = mapped_column(String(512))
    horoscope_pdf_url: Mapped[str | None] = mapped_column(String(512))
    horoscope: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Interactivity & Meta
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    subscription_tier: Mapped[str] = mapped_column(String(32), default="free", nullable=False)
    contact_views_remaining: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    compatibility_percentage: Mapped[int | None] = mapped_column(Integer, default=85)
    profile_completion_percentage: Mapped[int | None] = mapped_column(Integer, default=90)
    profile_views_count: Mapped[int | None] = mapped_column(Integer, default=0)
    interest_received_count: Mapped[int | None] = mapped_column(Integer, default=0)
    force_logout_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    photos: Mapped[list["ProfilePhoto"]] = relationship(back_populates="profile", cascade="all, delete-orphan")


class MasterDropdown(Base):
    """Dynamic dropdown values managed from the website admin panel."""
    __tablename__ = "master_dropdowns"
    __table_args__ = (Index("ix_master_dropdown_tenant_cat", "tenant_id", "category"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(80), nullable=False)
    label: Mapped[str] = mapped_column(String(160), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class SubscriptionPlanItem(Base):
    """Matrimony membership subscription plans managed by the website admin."""
    __tablename__ = "subscription_plans_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    price_str: Mapped[str] = mapped_column(String(40), nullable=False)
    price_paise: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_str: Mapped[str] = mapped_column(String(40), nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    features: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    contact_unlock_limit: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    interest_limit: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    is_popular: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    badge_text: Mapped[str | None] = mapped_column(String(40), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ProfileUnlockPurchase(Base):
    """Single profile view / pay-per-profile unlock payments."""
    __tablename__ = "profile_unlock_purchases"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    buyer_profile_id: Mapped[int] = mapped_column(ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    target_profile_id: Mapped[int] = mapped_column(ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    amount_paise: Mapped[int] = mapped_column(Integer, default=49900, nullable=False)
    payment_reference: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="completed", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class MatrimonyEventItem(Base):
    """Matrimony events managed by the admin."""
    __tablename__ = "matrimony_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    event_date: Mapped[str] = mapped_column(String(40), nullable=False)
    event_time: Mapped[str] = mapped_column(String(40), nullable=False)
    venue: Mapped[str] = mapped_column(String(180), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(512))
    entry_fee: Mapped[float] = mapped_column(Float, default=0.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AstrologerItem(Base):
    """Astrologers for consultation managed by admin."""
    __tablename__ = "astrologer_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    experience_years: Mapped[int] = mapped_column(Integer, default=10)
    languages: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=4.8)
    review_count: Mapped[int] = mapped_column(Integer, default=50)
    fee_per_consultation: Mapped[float] = mapped_column(Float, default=350.0)
    photo_url: Mapped[str | None] = mapped_column(String(512))
    available_slots: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ProfilePhoto(Base):
    __tablename__ = "profile_photos"
    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("member_profiles.id", ondelete="CASCADE"), index=True, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="pending", index=True, nullable=False)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("admin_users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    profile: Mapped[MemberProfile] = relationship(back_populates="photos")


class ProfileInteraction(Base):
    __tablename__ = "profile_interactions"
    __table_args__ = (Index("ix_interactions_pair", "tenant_id", "from_profile_id", "to_profile_id", unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    from_profile_id: Mapped[int] = mapped_column(ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False)
    to_profile_id: Mapped[int] = mapped_column(ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[str] = mapped_column(String(24), nullable=False)  # interest, shortlist, block
    status: Mapped[str] = mapped_column(String(24), default="sent", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class MobileCommand(Base):
    __tablename__ = "mobile_commands"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    target_profile_id: Mapped[int | None] = mapped_column(ForeignKey("member_profiles.id", ondelete="SET NULL"), index=True)
    command: Mapped[str] = mapped_column(String(80), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="queued", nullable=False)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("admin_users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AppConfiguration(Base):
    """Tenant-owned, versioned values consumed by the Flutter client."""
    __tablename__ = "app_configurations"
    __table_args__ = (Index("ix_app_configuration_tenant_key", "tenant_id", "key", unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    key: Mapped[str] = mapped_column(String(120), nullable=False)
    value: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("admin_users.id", ondelete="SET NULL"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
