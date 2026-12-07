from datetime import datetime
from typing import override

from kworktracker.domain.port.clock import Clock
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime
from tests.const import FIXED_DATETIME


class StubClock(Clock):
    def __init__(self, now: datetime = FIXED_DATETIME) -> None:
        self._now = now

    @override
    def now(self) -> TzAwareDatetime:
        return TzAwareDatetime(self._now)
