from abc import ABC, abstractmethod
from typing import override

from kworktracker.app.common.exception import ExternalServiceError
from kworktracker.domain.value_object.kwork import FetchedProjectSnapshot


class KworkProjectDataProviderError(ExternalServiceError):
    """Base exception for Kwork project data provider."""

    def __init__(self, reason: str) -> None:
        self.reason = reason

    @override
    def __str__(self) -> str:
        return f"ProjectDataProviderError: {self.reason}"


class RetryableKworkProjectDataProviderError(
    KworkProjectDataProviderError,
):
    """Temporary provider error."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)


class NonRetryableKworkProjectDataProviderError(
    KworkProjectDataProviderError,
):
    """Permanent provider error."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)


class KworkProjectDataProvider(ABC):
    @abstractmethod
    async def fetch(
        self,
    ) -> list[FetchedProjectSnapshot]:
        """Returns projects from the first page."""
        raise NotImplementedError
