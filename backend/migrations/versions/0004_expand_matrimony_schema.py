"""Expand the matrimony schema to match the member-profile domain.

Revision ID: 0004_expand_matrimony_schema
Revises: 0003_app_configuration
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0004_expand_matrimony_schema"
down_revision = "0003_app_configuration"
branch_labels = None
depends_on = None


def _has_table(name):
    return inspect(op.get_bind()).has_table(name)


def _has_column(table_name, column_name):
    return column_name in {column["name"] for column in inspect(op.get_bind()).get_columns(table_name)}


def _create_table_if_missing(name, *columns):
    if not _has_table(name):
        op.create_table(name, *columns)


def _create_index_if_missing(name, table_name, columns):
    if name not in {index["name"] for index in inspect(op.get_bind()).get_indexes(table_name)}:
        op.create_index(name, table_name, columns)


def upgrade():
    # All added profile fields are nullable so this migration is safe for an
    # already-populated database. Application-level defaults populate them for
    # every newly created profile.
    profile_columns = [
        sa.Column("matrimony_id", sa.String(32)),
        sa.Column("gender", sa.String(32)),
        sa.Column("weight", sa.String(32)),
        sa.Column("marital_status", sa.String(40)),
        sa.Column("mother_tongue", sa.String(40)),
        sa.Column("profile_created_by", sa.String(40)),
        sa.Column("community", sa.String(100)),
        sa.Column("sub_community", sa.String(100)),
        sa.Column("native_district", sa.String(100)),
        sa.Column("college", sa.String(160)),
        sa.Column("company", sa.String(160)),
        sa.Column("employment_type", sa.String(60)),
        sa.Column("work_location", sa.String(120)),
        sa.Column("annual_income", sa.String(80)),
        sa.Column("country", sa.String(80)),
        sa.Column("state", sa.String(80)),
        sa.Column("district", sa.String(100)),
        sa.Column("taluk", sa.String(100)),
        sa.Column("native_place", sa.String(120)),
        sa.Column("current_location", sa.String(160)),
        sa.Column("father_name", sa.String(160)),
        sa.Column("father_occupation", sa.String(160)),
        sa.Column("mother_name", sa.String(160)),
        sa.Column("mother_occupation", sa.String(160)),
        sa.Column("brothers_count", sa.Integer()),
        sa.Column("sisters_count", sa.Integer()),
        sa.Column("family_type", sa.String(60)),
        sa.Column("family_status", sa.String(60)),
        sa.Column("family_values", sa.String(60)),
        sa.Column("food_habits", sa.String(60)),
        sa.Column("smoking_habits", sa.String(32)),
        sa.Column("drinking_habits", sa.String(32)),
        sa.Column("hobbies", sa.JSON()),
        sa.Column("interests", sa.JSON()),
        sa.Column("about_me", sa.Text()),
        sa.Column("partner_expectations", sa.Text()),
        sa.Column("profile_photo", sa.String(512)),
        sa.Column("photos_list", sa.JSON()),
        sa.Column("primary_photo_index", sa.Integer()),
        sa.Column("photo_privacy", sa.String(40)),
        sa.Column("rasi", sa.String(80)),
        sa.Column("nakshatra", sa.String(80)),
        sa.Column("padham", sa.String(40)),
        sa.Column("lagnam", sa.String(80)),
        sa.Column("dosham", sa.String(120)),
        sa.Column("birth_time", sa.String(40)),
        sa.Column("birth_place", sa.String(120)),
        sa.Column("jathagam_image_url", sa.String(512)),
        sa.Column("horoscope_pdf_url", sa.String(512)),
        sa.Column("is_premium", sa.Boolean()),
        sa.Column("compatibility_percentage", sa.Integer()),
        sa.Column("profile_completion_percentage", sa.Integer()),
        sa.Column("profile_views_count", sa.Integer()),
        sa.Column("interest_received_count", sa.Integer()),
    ]
    for column in profile_columns:
        if not _has_column("member_profiles", column.name):
            op.add_column("member_profiles", column)

    for column in (
        "matrimony_id", "gender", "marital_status", "religion", "community",
        "caste", "native_district", "education", "profession", "annual_income",
        "district", "city", "rasi", "nakshatra",
    ):
        _create_index_if_missing(f"ix_member_profiles_{column}", "member_profiles", [column])

    _create_table_if_missing(
        "master_dropdowns",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(60), nullable=False),
        sa.Column("code", sa.String(80), nullable=False),
        sa.Column("label", sa.String(160), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    _create_index_if_missing("ix_master_dropdowns_tenant_id", "master_dropdowns", ["tenant_id"])
    _create_index_if_missing("ix_master_dropdowns_category", "master_dropdowns", ["category"])
    _create_index_if_missing("ix_master_dropdown_tenant_cat", "master_dropdowns", ["tenant_id", "category"])

    _create_table_if_missing(
        "subscription_plans_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("code", sa.String(32), nullable=False), sa.Column("name", sa.String(80), nullable=False),
        sa.Column("price_str", sa.String(40), nullable=False), sa.Column("price_paise", sa.Integer(), nullable=False),
        sa.Column("duration_str", sa.String(40), nullable=False), sa.Column("duration_days", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text()), sa.Column("features", sa.JSON(), nullable=False),
        sa.Column("contact_unlock_limit", sa.Integer(), nullable=False), sa.Column("interest_limit", sa.Integer(), nullable=False),
        sa.Column("is_popular", sa.Boolean(), nullable=False), sa.Column("badge_text", sa.String(40)),
        sa.Column("is_active", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    _create_index_if_missing("ix_subscription_plans_items_tenant_id", "subscription_plans_items", ["tenant_id"])

    _create_table_if_missing(
        "profile_unlock_purchases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("buyer_profile_id", sa.Integer(), sa.ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_profile_id", sa.Integer(), sa.ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("amount_paise", sa.Integer(), nullable=False), sa.Column("payment_reference", sa.String(100), nullable=False),
        sa.Column("status", sa.String(24), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    for column in ("tenant_id", "buyer_profile_id", "target_profile_id"):
        _create_index_if_missing(f"ix_profile_unlock_purchases_{column}", "profile_unlock_purchases", [column])

    _create_table_if_missing(
        "matrimony_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(180), nullable=False), sa.Column("category", sa.String(80), nullable=False),
        sa.Column("description", sa.Text()), sa.Column("event_date", sa.String(40), nullable=False),
        sa.Column("event_time", sa.String(40), nullable=False), sa.Column("venue", sa.String(180), nullable=False),
        sa.Column("district", sa.String(100), nullable=False), sa.Column("image_url", sa.String(512)),
        sa.Column("entry_fee", sa.Float(), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    _create_index_if_missing("ix_matrimony_events_tenant_id", "matrimony_events", ["tenant_id"])

    _create_table_if_missing(
        "astrologer_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(160), nullable=False), sa.Column("title", sa.String(180), nullable=False),
        sa.Column("experience_years", sa.Integer()), sa.Column("languages", sa.JSON(), nullable=False),
        sa.Column("rating", sa.Float()), sa.Column("review_count", sa.Integer()), sa.Column("fee_per_consultation", sa.Float()),
        sa.Column("photo_url", sa.String(512)), sa.Column("available_slots", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    _create_index_if_missing("ix_astrologer_items_tenant_id", "astrologer_items", ["tenant_id"])


def downgrade():
    op.drop_table("astrologer_items")
    op.drop_table("matrimony_events")
    op.drop_table("profile_unlock_purchases")
    op.drop_table("subscription_plans_items")
    op.drop_table("master_dropdowns")
    for column in (
        "matrimony_id", "gender", "marital_status", "religion", "community",
        "caste", "native_district", "education", "profession", "annual_income",
        "district", "city", "rasi", "nakshatra",
    ):
        op.drop_index(f"ix_member_profiles_{column}", table_name="member_profiles")
    for column in (
        "interest_received_count", "profile_views_count", "profile_completion_percentage",
        "compatibility_percentage", "is_premium", "horoscope_pdf_url", "jathagam_image_url",
        "birth_place", "birth_time", "dosham", "lagnam", "padham", "nakshatra", "rasi",
        "photo_privacy", "primary_photo_index", "photos_list", "profile_photo",
        "partner_expectations", "about_me", "interests", "hobbies", "drinking_habits",
        "smoking_habits", "food_habits", "family_values", "family_status", "family_type",
        "sisters_count", "brothers_count", "mother_occupation", "mother_name", "father_occupation",
        "father_name", "current_location", "native_place", "taluk", "district", "state", "country",
        "annual_income", "work_location", "employment_type", "company", "college", "native_district",
        "sub_community", "community", "profile_created_by", "mother_tongue", "marital_status", "weight",
        "gender", "matrimony_id",
    ):
        op.drop_column("member_profiles", column)
