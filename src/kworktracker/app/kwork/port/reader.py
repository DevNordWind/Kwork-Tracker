from abc import ABC, abstractmethod

from kworktracker.app.kwork.dto import KworkProjectDTO
from kworktracker.domain.kwork.value_object import (
    KworkProjectExternalId,
    KworkProjectId,
)


class KworkProjectReader(ABC):
    @abstractmethod
    async def read(self, kwork_id: KworkProjectId) -> KworkProjectDTO | None:
        raise NotImplementedError

    @abstractmethod
    async def read_by_external_id(
        self, external_id: KworkProjectExternalId
    ) -> KworkProjectDTO | None:
        raise NotImplementedError
