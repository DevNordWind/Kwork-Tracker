import asyncio
from datetime import UTC, datetime
from http import HTTPStatus

import aiohttp
from kwork.exceptions import (
    KworkBotException,
    KworkException,
    KworkHTTPException,
    KworkRetryExceeded,
)
from kwork.schema import WantWorker

from kworktracker.app.kwork.port.data_provider import (
    KworkProjectDataProviderError,
    KworkProjectDataProviderNotFoundError,
    NonRetryableKworkProjectDataProviderError,
    RetryableKworkProjectDataProviderError,
)
from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime
from kworktracker.domain.kwork.value_object import (
    FetchedProjectSnapshot,
    KworkProjectExternalId,
    KworkProjectSnapshot,
)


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


_RETRYABLE_STATUSES: frozenset[int] = frozenset(
    {
        HTTPStatus.REQUEST_TIMEOUT,  # 408
        HTTPStatus.TOO_EARLY,  # 425
        HTTPStatus.TOO_MANY_REQUESTS,  # 429
        HTTPStatus.INTERNAL_SERVER_ERROR,  # 500
        HTTPStatus.BAD_GATEWAY,  # 502
        HTTPStatus.SERVICE_UNAVAILABLE,  # 503
        HTTPStatus.GATEWAY_TIMEOUT,  # 504
    }
)


def map_kwork_error(  # noqa: PLR0911
    e: Exception, requested_project_id: int | None = None
) -> KworkProjectDataProviderError:
    match e:
        case KworkHTTPException(status=int(status)) if status in _RETRYABLE_STATUSES:
            return RetryableKworkProjectDataProviderError(
                reason=f"Kwork HTTP {status} on {e.method} {e.endpoint}"
            )
        case KworkHTTPException(status=int(status)):
            reason = f"Kwork HTTP {status} on {e.method} {e.endpoint}"
            match status:
                case HTTPStatus.NOT_FOUND:
                    return KworkProjectDataProviderNotFoundError(
                        requested_project_id=requested_project_id,
                        reason=f"The requested project with id {requested_project_id} was not found"  # noqa: E501
                        if requested_project_id is not None
                        else reason,
                    )
                case _:
                    return NonRetryableKworkProjectDataProviderError(reason=reason)
        case KworkHTTPException():
            return RetryableKworkProjectDataProviderError(
                reason=f"Invalid response from Kwork on {e.method} {e.endpoint}"
            )
        case KworkRetryExceeded():
            return RetryableKworkProjectDataProviderError(
                reason=f"Kwork client retries exhausted after {e.attempts} attempts"
            )
        case aiohttp.ClientError() | asyncio.TimeoutError():
            return RetryableKworkProjectDataProviderError(
                reason=f"Network error while calling Kwork: {type(e).__name__}"
            )
        case KworkBotException() | KworkException():
            return NonRetryableKworkProjectDataProviderError(
                reason=f"Kwork client error: {type(e).__name__}"
            )
        case _:
            return NonRetryableKworkProjectDataProviderError(
                reason=f"Unexpected error: {type(e).__name__}"
            )
