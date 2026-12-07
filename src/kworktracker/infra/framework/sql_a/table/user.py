from sqlalchemy import UUID, BigInteger, Column, Enum, Table

from kworktracker.domain.entity.user import User
from kworktracker.domain.enums.user import UserRole
from kworktracker.infra.framework.sql_a.custom_type import (
    TzAwareDatetimeType,
)
from kworktracker.infra.framework.sql_a.table.base import mapper_registry

from .base import metadata

user_table = Table(
    "User",
    metadata,
    Column(
        "id",
        UUID,
        primary_key=True,
    ),
    Column("telegram_id", BigInteger, nullable=False, unique=True),
    Column("role", Enum(UserRole), nullable=False),
    Column("reg_at", TzAwareDatetimeType, nullable=False),
)


def map_user() -> None:
    mapper_registry.map_imperatively(
        User,
        user_table,
        properties={
            "_id": user_table.c.id,
            "_telegram_id": user_table.c.telegram_id,
            "_role": user_table.c.role,
            "_reg_at": user_table.c.reg_at,
        },
    )
