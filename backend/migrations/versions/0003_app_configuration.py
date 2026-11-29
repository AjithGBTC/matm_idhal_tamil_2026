"""Database-backed mobile application configuration.

Revision ID: 0003_app_configuration
Revises: 0002_matrimony_domain
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_app_configuration"
down_revision = "0002_matrimony_domain"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "app_configurations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("key", sa.String(120), nullable=False),
        sa.Column("value", sa.JSON(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("updated_by", sa.Integer(), sa.ForeignKey("admin_users.id", ondelete="SET NULL")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("tenant_id", "key", name="ix_app_configuration_tenant_key"),
    )
    op.create_index("ix_app_configurations_tenant_id", "app_configurations", ["tenant_id"])


def downgrade():
    op.drop_table("app_configurations")
