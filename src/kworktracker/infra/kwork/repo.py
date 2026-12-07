from typing import override

from sqlalchemy import BigInteger, select
from sqlalchemy.ext.asyncio import AsyncSession

from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.domain.entity.kwork import KworkProject
from kworktracker.domain.value_object.kwork import KworkProjectId
from kworktracker.infra.framework.sql_a.table.kwork import project_table


class SqlAKworkProjectRepo(KworkProjectRepo):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, project: KworkProject) -> None:
        self._session.add(project)

    @override
    async def get(self, project_id: KworkProjectId) -> KworkProject | None:
        stmt = select(KworkProject).where(project_table.c.id == project_id)

        return await self._session.scalar(stmt)

    @override
    async def get_by_external_id(self, external_id: int) -> KworkProject | None:
        stmt = select(KworkProject).where(
            project_table.c.data["id"].astext.cast(BigInteger) == external_id
        )

        return await self._session.scalar(stmt)
