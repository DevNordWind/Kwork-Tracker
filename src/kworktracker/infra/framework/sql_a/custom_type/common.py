from datetime import datetime
from typing import override

from sqlalchemy import Dialect, TypeDecorator
from sqlalchemy.sql.sqltypes import DateTime

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime


class TzAwareDatetimeType(TypeDecorator[TzAwareDatetime]):
    impl = DateTime(timezone=True)
    cache_ok = True

    @override
    def process_bind_param(
        self, value: TzAwareDatetime | None, dialect: Dialect
    ) -> datetime | None:
        if value is None:
            return None

        return value.value

    @override
    def process_result_value(
        self, value: datetime | None, dialect: Dialect
    ) -> TzAwareDatetime | None:
        if value is None:
            return None

        return TzAwareDatetime(value=value)
