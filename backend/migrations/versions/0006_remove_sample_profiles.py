"""Remove the legacy demo member profiles from deployed environments.

Revision ID: 0006_remove_sample_profiles
Revises: 0005_profile_password_hash
"""

from alembic import op


revision = "0006_remove_sample_profiles"
down_revision = "0005_profile_password_hash"
branch_labels = None
depends_on = None


def upgrade():
    # These are the four exact profiles previously created by seed_database.
    op.execute(
        "DELETE FROM member_profiles "
        "WHERE (matrimony_id, email) IN ("
        "('TNM10001', 'kavitha@example.com'), "
        "('TNM10002', 'karthik@example.com'), "
        "('TNM10003', 'priya@example.com'), "
        "('TNM10004', 'aravind@example.com')"
        ")"
    )


def downgrade():
    # Demo records must not be recreated on downgrade.
    pass
