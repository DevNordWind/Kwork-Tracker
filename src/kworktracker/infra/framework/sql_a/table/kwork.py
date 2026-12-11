from sqlalchemy import UUID, Column, Table
from sqlalchemy.types import BigInteger

from kworktracker.domain.kwork.entity import KworkProject
from kworktracker.infra.framework.sql_a.custom_type import (
    KworkProjectSnapshotType,
    TzAwareDatetimeType,
)
from kworktracker.infra.framework.sql_a.table.base import mapper_registry

from .base import metadata

project_table = Table(
    "KworkProject",
    metadata,
    Column(
        "id",
        UUID,
        primary_key=True,
    ),
    Column("external_id", BigInteger, unique=True, nullable=False, index=True),
    Column("snapshot", KworkProjectSnapshotType, nullable=False),
    Column("created_at", TzAwareDatetimeType, nullable=False),
    Column("refreshed_at", TzAwareDatetimeType, nullable=True),
)


def map_project() -> None:
    mapper_registry.map_imperatively(
        KworkProject,
        project_table,
        properties={
            "_id": project_table.c.id,
            "_external_id": project_table.c.external_id,
            "_snapshot": project_table.c.snapshot,
            "_created_at": project_table.c.created_at,
            "_refreshed_at": project_table.c.refreshed_at,
        },
    )
