from dataclasses import dataclass
from typing import override

from kwork import Kwork
from kwork.schema import WantWorker

from kworktracker.app.kwork.port.data_provider import (
    KworkProjectDataProvider,
)
from kworktracker.domain.kwork.value_object import FetchedProjectSnapshot
from kworktracker.infra.kwork.provider.mapper import ProjectDataMapper, map_kwork_error


@dataclass(slots=True, frozen=True)
class ProviderConfig:
    category_ids: list[str | int]


class AioHTTPKworkProjectDataProvider(KworkProjectDataProvider):
    def __init__(
        self,
        kwork: Kwork,
        config: ProviderConfig,
        mapper: ProjectDataMapper | None = None,
    ) -> None:
        self._kwork = kwork
        self._config = config
        self._mapper: ProjectDataMapper = mapper or ProjectDataMapper(
            base_url="https://kwork.ru"
        )

    @override
    async def fetch_many(
        self,
    ) -> list[FetchedProjectSnapshot]:
        try:
            projects = await self._kwork.get_projects(
                categories_ids=self._config.category_ids, page=1
            )
        except Exception as e:
            raise map_kwork_error(e) from e

        return [self._mapper.map(src=project) for project in projects]

    @override
    async def fetch(self, project_id: int) -> FetchedProjectSnapshot:
        try:
            data = await self._kwork.request(
                method="POST", endpoint="project", use_token=True, id=project_id
            )
            project = WantWorker(**data["response"])
        except Exception as e:
            raise map_kwork_error(e, requested_project_id=project_id) from e

        return self._mapper.map(src=project)
