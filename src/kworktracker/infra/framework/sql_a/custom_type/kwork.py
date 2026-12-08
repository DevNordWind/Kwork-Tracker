from datetime import datetime
from typing import Any, override

from sqlalchemy import Dialect, Text, TypeDecorator
from sqlalchemy.dialects.postgresql import JSONB

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime
from kworktracker.domain.kwork.value_object import KworkProjectSnapshot


class KworkProjectSnapshotType(TypeDecorator[KworkProjectSnapshot]):
    impl = JSONB(none_as_null=True, astext_type=Text())
    cache_ok = True

    @override
    def process_bind_param(
        self, value: KworkProjectSnapshot | None, dialect: Dialect
    ) -> dict[str, Any] | None:
        if value is None:
            return None

        return {
            "name": value.name,
            "description": value.description,
            "offers": value.offers,
            "link": value.link,
            "desired_budget": value.desired_budget,
            "permissible_budget": value.permissible_budget,
            "created_at": value.created_at.value.isoformat(),
            "hiring_percentage": value.hiring_percentage,
        }

    @override
    def process_result_value(
        self, value: dict[str, Any] | None, dialect: Dialect
    ) -> KworkProjectSnapshot | None:
        if value is None:
            return None

        return KworkProjectSnapshot(
            name=value["name"],
            description=value["description"],
            offers=value["offers"],
            link=value["link"],
            desired_budget=value["desired_budget"],
            permissible_budget=value["permissible_budget"],
            created_at=TzAwareDatetime(datetime.fromisoformat(value["created_at"])),
            hiring_percentage=value["hiring_percentage"],
        )
