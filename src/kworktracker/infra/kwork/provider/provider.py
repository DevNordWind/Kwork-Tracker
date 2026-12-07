from dataclasses import dataclass
from typing import override

from kwork import Kwork

from kworktracker.app.kwork.port.data_provider import (
    KworkProjectDataProvider,
    NonRetryableKworkProjectDataProviderError,
)
from kworktracker.domain.value_object.kwork import (
    FetchedProjectSnapshot,
)
from kworktracker.infra.kwork.provider.mapper import ProjectDataMapper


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
    async def fetch(
        self,
    ) -> list[FetchedProjectSnapshot]:
        try:
            projects = await self._kwork.get_projects(
                categories_ids=self._config.category_ids, page=1
            )
        except Exception as e:
            raise NonRetryableKworkProjectDataProviderError(
                reason="Error"
            ) from e  # TODO: Implement errors mapping  # noqa: FIX002, TD002, TD003

        return [self._mapper.map(src=project) for project in projects]
