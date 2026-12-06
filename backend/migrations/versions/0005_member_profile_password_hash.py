"""Add password hashes for member-profile authentication.

Revision ID: 0005_member_profile_password_hash
Revises: 0004_expand_matrimony_schema
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "0005_member_profile_password_hash"
down_revision = "0004_expand_matrimony_schema"
branch_labels = None
depends_on = None


def upgrade():
    """Add the column when upgrading databases already at revision 0004."""
    columns = {column["name"] for column in inspect(op.get_bind()).get_columns("member_profiles")}
    if "password_hash" not in columns:
        op.add_column("member_profiles", sa.Column("password_hash", sa.String(length=255), nullable=True))


def downgrade():
    columns = {column["name"] for column in inspect(op.get_bind()).get_columns("member_profiles")}
    if "password_hash" in columns:
        op.drop_column("member_profiles", "password_hash")
