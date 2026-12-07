from datetime import UTC, datetime

from kwork.schema import WantWorker

from kworktracker.app.kwork.port.data_provider import (
    NonRetryableKworkProjectDataProviderError,
)
from kworktracker.domain.value_object.kwork import (
    FetchedProjectSnapshot,
    KworkProjectExternalId,
    KworkProjectSnapshot,
)
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime


def _require[T](value: T | None, field: str) -> T:
    if value is None:
        raise NonRetryableKworkProjectDataProviderError(
            reason=f"Missing required field '{field}'"
        )

    return value


class ProjectDataMapper:
    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def map(self, src: WantWorker) -> FetchedProjectSnapshot:
        project_id = _require(src.id, "id")

        return FetchedProjectSnapshot(
            external_id=KworkProjectExternalId(project_id),
            snapshot=KworkProjectSnapshot(
                name=_require(src.title, "title"),
                description=_require(src.description, "description"),
                link=f"{self._base_url}/projects/{project_id}",
                desired_budget=src.price,
                permissible_budget=_require(
                    src.possible_price_limit, "possible_price_limit"
                ),
                created_at=TzAwareDatetime(
                    datetime.fromtimestamp(
                        _require(src.date_confirm, "date_confirm"), tz=UTC
                    )
                ),
                hiring_percentage=src.user_hired_percent,
                offers=_require(src.offers, "offers"),
            ),
        )
