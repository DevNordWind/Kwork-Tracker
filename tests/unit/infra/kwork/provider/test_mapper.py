from http import HTTPStatus

import aiohttp
import pytest
from kwork.exceptions import (
    KworkBotException,
    KworkException,
    KworkHTTPException,
    KworkRetryExceeded,
)

from kworktracker.app.kwork.port.data_provider import (
    KworkProjectDataProviderNotFoundError,
    NonRetryableKworkProjectDataProviderError,
    RetryableKworkProjectDataProviderError,
)
from kworktracker.infra.kwork.provider.mapper import map_kwork_error

METHOD = "POST"
ENDPOINT = "wants"
PROJECT_ID = 42


def make_http_error(
    status: int | None,
    *,
    method: str | None = METHOD,
    endpoint: str | None = ENDPOINT,
) -> KworkHTTPException:
    return KworkHTTPException(
        "http error", status=status, method=method, endpoint=endpoint
    )


class TestMapKworkError:
    @pytest.mark.parametrize(
        "status",
        [
            HTTPStatus.REQUEST_TIMEOUT,
            HTTPStatus.TOO_EARLY,
            HTTPStatus.TOO_MANY_REQUESTS,
            HTTPStatus.INTERNAL_SERVER_ERROR,
            HTTPStatus.BAD_GATEWAY,
            HTTPStatus.SERVICE_UNAVAILABLE,
            HTTPStatus.GATEWAY_TIMEOUT,
        ],
        ids=lambda s: str(s.value),
    )
    def test_maps_transient_http_status_to_retryable_error(
        self, status: HTTPStatus
    ) -> None:
        # Arrange
        error = make_http_error(status.value)

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is RetryableKworkProjectDataProviderError
        assert result.reason == f"Kwork HTTP {status.value} on {METHOD} {ENDPOINT}"

    @pytest.mark.parametrize(
        "status",
        [
            HTTPStatus.BAD_REQUEST,
            HTTPStatus.UNAUTHORIZED,
            HTTPStatus.FORBIDDEN,
            HTTPStatus.CONFLICT,
            HTTPStatus.NOT_IMPLEMENTED,
        ],
        ids=lambda s: str(s.value),
    )
    def test_maps_non_transient_http_status_to_non_retryable_error(
        self, status: HTTPStatus
    ) -> None:
        # Arrange
        error = make_http_error(status.value)

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is NonRetryableKworkProjectDataProviderError
        assert result.reason == f"Kwork HTTP {status.value} on {METHOD} {ENDPOINT}"

    def test_maps_http_404_to_not_found_error_with_project_id(self) -> None:
        # Arrange
        error = make_http_error(HTTPStatus.NOT_FOUND)

        # Act
        result = map_kwork_error(error, requested_project_id=PROJECT_ID)

        # Assert
        assert type(result) is KworkProjectDataProviderNotFoundError
        assert result.requested_project_id == PROJECT_ID
        assert (
            result.reason == f"The requested project with id {PROJECT_ID} was not found"
        )

    def test_maps_http_404_without_project_id_to_not_found_error_with_http_reason(
        self,
    ) -> None:
        # Arrange
        error = make_http_error(HTTPStatus.NOT_FOUND)

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is KworkProjectDataProviderNotFoundError
        assert result.requested_project_id is None
        assert result.reason == f"Kwork HTTP 404 on {METHOD} {ENDPOINT}"

    def test_maps_http_404_with_zero_project_id_to_project_specific_reason(
        self,
    ) -> None:
        # Arrange
        error = make_http_error(HTTPStatus.NOT_FOUND)

        # Act
        result = map_kwork_error(error, requested_project_id=0)

        # Assert
        assert type(result) is KworkProjectDataProviderNotFoundError
        assert result.requested_project_id == 0
        assert result.reason == "The requested project with id 0 was not found"

    def test_ignores_project_id_for_non_404_http_status(self) -> None:
        # Arrange
        error = make_http_error(HTTPStatus.SERVICE_UNAVAILABLE)

        # Act
        result = map_kwork_error(error, requested_project_id=PROJECT_ID)

        # Assert
        assert type(result) is RetryableKworkProjectDataProviderError
        assert result.reason == f"Kwork HTTP 503 on {METHOD} {ENDPOINT}"

    def test_maps_http_error_without_status_to_retryable_invalid_response_error(
        self,
    ) -> None:
        # Arrange
        error = make_http_error(None)

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is RetryableKworkProjectDataProviderError
        assert result.reason == f"Invalid response from Kwork on {METHOD} {ENDPOINT}"

    def test_maps_retry_exceeded_to_retryable_error_with_attempts(self) -> None:
        # Arrange
        error = KworkRetryExceeded("exhausted", attempts=5)

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is RetryableKworkProjectDataProviderError
        assert result.reason == "Kwork client retries exhausted after 5 attempts"

    @pytest.mark.parametrize(
        "error",
        [
            pytest.param(aiohttp.ClientConnectionError(), id="client_connection_error"),
            pytest.param(aiohttp.ServerTimeoutError(), id="server_timeout_error"),
            pytest.param(aiohttp.ClientPayloadError(), id="client_payload_error"),
            pytest.param(TimeoutError(), id="asyncio_timeout_error"),
        ],
    )
    def test_maps_network_error_to_retryable_error_with_error_type_name(
        self, error: Exception
    ) -> None:
        # Arrange
        expected_reason = f"Network error while calling Kwork: {type(error).__name__}"

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is RetryableKworkProjectDataProviderError
        assert result.reason == expected_reason

    @pytest.mark.parametrize(
        "error",
        [
            pytest.param(KworkException("boom"), id="kwork_exception"),
            pytest.param(KworkBotException(), id="kwork_bot_exception"),
        ],
    )
    def test_maps_kwork_client_error_to_non_retryable_error_with_error_type_name(
        self, error: Exception
    ) -> None:
        # Arrange
        expected_reason = f"Kwork client error: {type(error).__name__}"

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is NonRetryableKworkProjectDataProviderError
        assert result.reason == expected_reason

    @pytest.mark.parametrize(
        "error",
        [
            pytest.param(ValueError("oops"), id="value_error"),
            pytest.param(RuntimeError(), id="runtime_error"),
        ],
    )
    def test_maps_unknown_error_to_non_retryable_error_with_error_type_name(
        self, error: Exception
    ) -> None:
        # Arrange
        expected_reason = f"Unexpected error: {type(error).__name__}"

        # Act
        result = map_kwork_error(error)

        # Assert
        assert type(result) is NonRetryableKworkProjectDataProviderError
        assert result.reason == expected_reason
