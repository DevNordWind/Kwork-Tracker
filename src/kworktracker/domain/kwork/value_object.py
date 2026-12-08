from dataclasses import dataclass
from typing import NewType
from uuid import UUID

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime

KworkProjectId = NewType("KworkProjectId", UUID)
KworkProjectExternalId = NewType("KworkProjectExternalId", int)


@dataclass(slots=True, frozen=True)
class KworkProjectSnapshot:
    name: str
    description: str
    link: str

    offers: int

    desired_budget: int | None
    permissible_budget: int

    created_at: TzAwareDatetime

    hiring_percentage: float | None


@dataclass(slots=True, frozen=True)
class FetchedProjectSnapshot:
    external_id: KworkProjectExternalId
    snapshot: KworkProjectSnapshot
