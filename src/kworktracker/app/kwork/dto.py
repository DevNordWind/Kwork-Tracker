from datetime import datetime
from typing import TypedDict
from uuid import UUID


class KworkProjectSnapshotDTO(TypedDict):
    name: str
    description: str
    link: str

    offers: int

    desired_budget: int | None
    permissible_budget: int

    created_at: datetime

    hiring_percentage: float | None


class KworkProjectDTO(TypedDict):
    id: UUID
    external_id: int

    snapshot: KworkProjectSnapshotDTO

    created_at: datetime
    refreshed_at: datetime | None
