"""Matrimony member profiles, moderation, interactions, and remote commands."""
from alembic import op
import sqlalchemy as sa

revision = "0002_matrimony_domain"
down_revision = "0001_initial_platform"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("member_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("full_name", sa.String(160), nullable=False), sa.Column("email", sa.String(254)), sa.Column("mobile", sa.String(24)),
        sa.Column("age", sa.Integer()), sa.Column("height_cm", sa.Integer()), sa.Column("religion", sa.String(80)), sa.Column("caste", sa.String(100)),
        sa.Column("education", sa.String(160)), sa.Column("profession", sa.String(160)), sa.Column("income_paise", sa.Integer()), sa.Column("city", sa.String(100)),
        sa.Column("lifestyle", sa.JSON(), nullable=False), sa.Column("horoscope", sa.JSON(), nullable=False), sa.Column("privacy", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False), sa.Column("is_verified", sa.Boolean(), nullable=False), sa.Column("verification_status", sa.String(24), nullable=False),
        sa.Column("subscription_tier", sa.String(32), nullable=False), sa.Column("contact_views_remaining", sa.Integer(), nullable=False), sa.Column("force_logout_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_member_profiles_tenant_id", "member_profiles", ["tenant_id"])
    op.create_index("ix_member_profiles_tenant_search", "member_profiles", ["tenant_id", "is_active", "is_verified"])
    op.create_table("profile_photos", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("profile_id", sa.Integer(), sa.ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False), sa.Column("storage_key", sa.String(512), nullable=False), sa.Column("status", sa.String(24), nullable=False), sa.Column("rejection_reason", sa.Text()), sa.Column("reviewed_by", sa.Integer(), sa.ForeignKey("admin_users.id", ondelete="SET NULL")), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_profile_photos_profile_id", "profile_photos", ["profile_id"])
    op.create_index("ix_profile_photos_status", "profile_photos", ["status"])
    op.create_table("profile_interactions", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False), sa.Column("from_profile_id", sa.Integer(), sa.ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False), sa.Column("to_profile_id", sa.Integer(), sa.ForeignKey("member_profiles.id", ondelete="CASCADE"), nullable=False), sa.Column("kind", sa.String(24), nullable=False), sa.Column("status", sa.String(24), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False), sa.UniqueConstraint("tenant_id", "from_profile_id", "to_profile_id", name="ix_interactions_pair"))
    op.create_index("ix_profile_interactions_tenant_id", "profile_interactions", ["tenant_id"])
    op.create_table("mobile_commands", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False), sa.Column("target_profile_id", sa.Integer(), sa.ForeignKey("member_profiles.id", ondelete="SET NULL")), sa.Column("command", sa.String(80), nullable=False), sa.Column("payload", sa.JSON(), nullable=False), sa.Column("status", sa.String(24), nullable=False), sa.Column("created_by", sa.Integer(), sa.ForeignKey("admin_users.id", ondelete="SET NULL")), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_mobile_commands_tenant_id", "mobile_commands", ["tenant_id"])
    op.create_index("ix_mobile_commands_target_profile_id", "mobile_commands", ["target_profile_id"])


def downgrade():
    op.drop_table("mobile_commands")
    op.drop_table("profile_interactions")
    op.drop_table("profile_photos")
    op.drop_table("member_profiles")
