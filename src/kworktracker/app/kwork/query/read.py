from dataclasses import dataclass
from uuid import UUID

from kworktracker.app.common.exception import InvalidValueError
from kworktracker.app.kwork.dto import KworkProjectDTO
from kworktracker.app.kwork.port.reader import KworkProjectReader
from kworktracker.domain.kwork.exception import KworkProjectNotFoundError
from kworktracker.domain.kwork.value_object import (
    KworkProjectExternalId,
    KworkProjectId,
)


class ReadKworkProjectQueryError(InvalidValueError):
    def __init__(self) -> None:
        super().__init__(
            "ReadKworkProjectQuery requires exactly one of `id` or `external_id`"
        )


@dataclass(slots=True, frozen=True, kw_only=True)
class ReadKworkProjectQuery:
    id: UUID | None = None
    external_id: int | None = None

    def __post_init__(self) -> None:
        if (self.id is None) == (self.external_id is None):
            raise ReadKworkProjectQueryError

    def unwrap(self) -> KworkProjectId | KworkProjectExternalId:
        if self.id is not None:
            return KworkProjectId(self.id)
        if self.external_id is not None:
            return KworkProjectExternalId(self.external_id)

        raise ReadKworkProjectQueryError


class ReadKworkProject:
    def __init__(self, reader: KworkProjectReader) -> None:
        self._reader = reader

    async def __call__(self, query: ReadKworkProjectQuery) -> KworkProjectDTO:
        ident = query.unwrap()

        kwork: KworkProjectDTO | None
        match ident:
            case UUID():
                kwork = await self._reader.read(kwork_id=ident)
            case int():
                kwork = await self._reader.read_by_external_id(external_id=ident)

        if kwork is None:
            raise KworkProjectNotFoundError(ident=ident)

        return kwork
