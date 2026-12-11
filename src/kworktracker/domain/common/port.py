from abc import abstractmethod
from typing import Protocol
from uuid import UUID

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime


class UUIDProvider(Protocol):
    @abstractmethod
    def __call__(self) -> UUID:
        raise NotImplementedError


class Clock(Protocol):
    """Implementations must return tz-aware datetime."""

    @abstractmethod
    def now(self) -> TzAwareDatetime:
        raise NotImplementedError
