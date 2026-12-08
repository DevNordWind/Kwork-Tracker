from datetime import UTC, datetime
from typing import Final
from uuid import UUID

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime

FIXED_DATETIME: Final[datetime] = datetime(2026, 11, 21, 14, 23, 28, 452804, tzinfo=UTC)
FIXED_AWARE_DT: Final[TzAwareDatetime] = TzAwareDatetime(FIXED_DATETIME)
FIXED_UUID: Final[UUID] = UUID("01a1fe7d-44c0-7182-afd1-50ef438054b3")
