import uuid

from sqlalchemy import JSON, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import TypeDecorator


class UUIDType(TypeDecorator):
    """
    Portable UUID type.

    PostgreSQL:
        stores native UUID values.

    SQLite:
        stores UUID values as strings.
    """

    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            from sqlalchemy.dialects.postgresql import UUID

            return dialect.type_descriptor(
                UUID(as_uuid=True)
            )

        return dialect.type_descriptor(
            String(36)
        )

    def process_bind_param(self, value, dialect):
        if value is None:
            return None

        if isinstance(value, uuid.UUID):
            return value if dialect.name == "postgresql" else str(value)

        parsed = uuid.UUID(str(value))

        return parsed if dialect.name == "postgresql" else str(parsed)

    def process_result_value(self, value, dialect):
        if value is None:
            return None

        if isinstance(value, uuid.UUID):
            return value

        return uuid.UUID(str(value))


def json_type():
    """Portable JSON/JSONB database type."""

    return JSON().with_variant(
        JSONB(),
        "postgresql",
    )