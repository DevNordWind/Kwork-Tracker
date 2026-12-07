from sqlalchemy import UUID, Column, Index, Table, text

from kworktracker.domain.entity.kwork import KworkProject
from kworktracker.infra.framework.sql_a.custom_type import (
    KworkProjectDataType,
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
    Column("data", KworkProjectDataType, nullable=False),
    Column("created_at", TzAwareDatetimeType, nullable=False),
    Column("refreshed_at", TzAwareDatetimeType, nullable=True),
    Index(
        "uq_KworkProject_data_id",
        text("((data ->> 'id')::bigint)"),
        unique=True,
    ),
)


def map_project() -> None:
    mapper_registry.map_imperatively(
        KworkProject,
        project_table,
        properties={
            "_id": project_table.c.id,
            "_data": project_table.c.data,
            "_created_at": project_table.c.created_at,
            "_refreshed_at": project_table.c.refreshed_at,
        },
    )
