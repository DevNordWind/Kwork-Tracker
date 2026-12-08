from typing import override

from sqlalchemy.ext.asyncio import AsyncSession

from kworktracker.app.kwork.dto import KworkProjectDTO
from kworktracker.app.kwork.port.reader import KworkProjectReader
from kworktracker.domain.kwork.value_object import (
    KworkProjectExternalId,
    KworkProjectId,
)

from .mapper import to_dto
from .select import BY_EXTERNAL_ID, BY_ID


class SqlAKworkProjectReader(KworkProjectReader):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def read(self, kwork_id: KworkProjectId) -> KworkProjectDTO | None:
        result = await self._session.execute(BY_ID, {"ident": kwork_id})
        row = result.one_or_none()
        return None if row is None else to_dto(row)

    @override
    async def read_by_external_id(
        self, external_id: KworkProjectExternalId
    ) -> KworkProjectDTO | None:
        result = await self._session.execute(BY_EXTERNAL_ID, {"ident": external_id})
        row = result.one_or_none()

        return None if row is None else to_dto(row)
