"""Index session expiry for periodic cleanup.

Revision ID: 20261125_0002
Revises: 20261125_0001
"""
from alembic import op
from sqlalchemy import inspect

revision = "20261125_0002"
down_revision = "20261125_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    indexes = {index["name"] for index in inspect(op.get_bind()).get_indexes("access_sessions")}
    if "ix_access_sessions_expires_at" not in indexes:
        op.create_index(
            "ix_access_sessions_expires_at",
            "access_sessions",
            ["expires_at"],
        )


def downgrade() -> None:
    indexes = {index["name"] for index in inspect(op.get_bind()).get_indexes("access_sessions")}
    if "ix_access_sessions_expires_at" in indexes:
        op.drop_index("ix_access_sessions_expires_at", table_name="access_sessions")
