from abc import ABC, abstractmethod
from typing import override

from kworktracker.app.common.exception import ExternalServiceError
from kworktracker.domain.kwork.value_object import FetchedProjectSnapshot


class KworkProjectDataProviderError(ExternalServiceError):
    """Base exception for Kwork project data provider."""

    def __init__(self, reason: str) -> None:
        super().__init__()
        self.reason = reason

    @override
    def __str__(self) -> str:
        return f"ProjectDataProviderError: {self.reason}"


class RetryableKworkProjectDataProviderError(
    KworkProjectDataProviderError,
):
    """Temporary provider error."""


class NonRetryableKworkProjectDataProviderError(
    KworkProjectDataProviderError,
):
    """Permanent provider error."""


class KworkProjectDataProviderNotFoundError(NonRetryableKworkProjectDataProviderError):
    def __init__(self, requested_project_id: int | None, reason: str) -> None:
        super().__init__(reason=reason)
        self.requested_project_id = requested_project_id


class KworkProjectDataProvider(ABC):
    @abstractmethod
    async def fetch_many(
        self,
    ) -> list[FetchedProjectSnapshot]:
        """Returns projects from the first page."""
        raise NotImplementedError

    @abstractmethod
    async def fetch(self, project_id: int) -> FetchedProjectSnapshot:
        """Returns projects by id."""
        raise NotImplementedError
