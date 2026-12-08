from datetime import datetime
from typing import override

from kworktracker.domain.common.port import Clock
from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime
from tests.const import FIXED_DATETIME


class StubClock(Clock):
    def __init__(self, now: datetime = FIXED_DATETIME) -> None:
        self._now = now

    @override
    def now(self) -> TzAwareDatetime:
        return TzAwareDatetime(self._now)
