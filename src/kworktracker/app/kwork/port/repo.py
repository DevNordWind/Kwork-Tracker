from abc import ABC, abstractmethod

from kworktracker.domain.entity.kwork import KworkProject
from kworktracker.domain.value_object.kwork import (
    KworkProjectExternalId,
    KworkProjectId,
)


class KworkProjectRepo(ABC):
    @abstractmethod
    async def add(self, project: KworkProject) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get(self, project_id: KworkProjectId) -> KworkProject | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_external_id(
        self, external_id: KworkProjectExternalId
    ) -> KworkProject | None:
        raise NotImplementedError
