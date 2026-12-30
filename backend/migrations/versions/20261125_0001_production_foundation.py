"""Create application schema and tenant security fields.

Revision ID: 20261125_0001
Revises:
"""
from alembic import op
from sqlalchemy import Column, String, inspect

from app.database import Base
import app.models  # noqa: F401

revision = "20261125_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, checkfirst=True)
    inspector = inspect(bind)
    dataset_columns = {column["name"] for column in inspector.get_columns("datasets")}
    if "owner_id" not in dataset_columns:
        op.add_column("datasets", Column("owner_id", String(36), nullable=True))
    dataset_indexes = {index["name"] for index in inspector.get_indexes("datasets")}
    if "ix_datasets_owner_id" not in dataset_indexes:
        op.create_index("ix_datasets_owner_id", "datasets", ["owner_id"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    for table in ("report_artifacts", "document_chunks", "documents", "access_sessions", "users"):
        if inspector.has_table(table):
            op.drop_table(table)
    dataset_columns = {column["name"] for column in inspector.get_columns("datasets")}
    if "owner_id" in dataset_columns:
        indexes = {index["name"] for index in inspector.get_indexes("datasets")}
        if "ix_datasets_owner_id" in indexes:
            op.drop_index("ix_datasets_owner_id", table_name="datasets")
        op.drop_column("datasets", "owner_id")
