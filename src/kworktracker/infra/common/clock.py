from datetime import UTC, datetime
from typing import override

from kworktracker.domain.common.port import Clock
from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime


class SystemClock(Clock):
    @override
    def now(self) -> TzAwareDatetime:
        return TzAwareDatetime(value=datetime.now(UTC))
