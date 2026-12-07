from datetime import datetime
from typing import Any, override

from sqlalchemy import Dialect, Text, TypeDecorator
from sqlalchemy.dialects.postgresql import JSONB

from kworktracker.domain.value_object.kwork import KworkProjectData
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime


class KworkProjectDataType(TypeDecorator[KworkProjectData]):
    impl = JSONB(none_as_null=True, astext_type=Text())
    cache_ok = True

    @override
    def process_bind_param(
        self, value: KworkProjectData | None, dialect: Dialect
    ) -> dict[str, Any] | None:
        if value is None:
            return None

        return {
            "id": value.id,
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
    ) -> KworkProjectData | None:
        if value is None:
            return None

        return KworkProjectData(
            id=value["id"],
            name=value["name"],
            description=value["description"],
            offers=value["offers"],
            link=value["link"],
            desired_budget=value["desired_budget"],
            permissible_budget=value["permissible_budget"],
            created_at=TzAwareDatetime(datetime.fromisoformat(value["created_at"])),
            hiring_percentage=value["hiring_percentage"],
        )
