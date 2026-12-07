from dataclasses import dataclass
from typing import NewType
from uuid import UUID

from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime

KworkProjectId = NewType("KworkProjectId", UUID)


@dataclass(slots=True, frozen=True)
class KworkProjectData:
    id: int

    name: str
    description: str
    link: str

    offers: int

    desired_budget: int | None
    permissible_budget: int

    created_at: TzAwareDatetime

    hiring_percentage: float | None
