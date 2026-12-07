from abc import abstractmethod
from typing import Protocol

from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime


class Clock(Protocol):
    """Implementations must return tz-aware datetime."""

    @abstractmethod
    def now(self) -> TzAwareDatetime:
        raise NotImplementedError
