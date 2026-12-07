from datetime import UTC, datetime
from typing import override

from kworktracker.domain.port.clock import Clock
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime


class SystemClock(Clock):
    @override
    def now(self) -> TzAwareDatetime:
        return TzAwareDatetime(value=datetime.now(UTC))
