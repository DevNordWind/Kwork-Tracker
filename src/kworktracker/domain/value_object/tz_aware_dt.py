from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

from kworktracker.domain.exception.tz_aware_dt import NaiveDatetimeError


@dataclass(slots=True, frozen=True, order=True)
class TzAwareDatetime:
    value: datetime

    def __post_init__(self) -> None:
        if self.value.tzinfo is None or self.value.utcoffset() is None:
            raise NaiveDatetimeError(self.value)

        object.__setattr__(self, "value", self.value.astimezone(UTC))

    def with_offset(
        self, offset: timedelta, direction: Literal["future", "past"] = "future"
    ) -> TzAwareDatetime:
        if direction == "past":
            return TzAwareDatetime(self.value - offset)

        return TzAwareDatetime(self.value + offset)

    def __str__(self) -> str:
        return self.value.isoformat()
