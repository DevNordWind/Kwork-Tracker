from datetime import datetime
from typing import Any

from sqlalchemy import Row

from kworktracker.app.kwork.dto import KworkProjectDTO, KworkProjectSnapshotDTO


def to_dto(row: Row[*tuple[Any, ...]]) -> KworkProjectDTO:
    snapshot: KworkProjectSnapshotDTO = {
        "name": row.snapshot["name"],
        "description": row.snapshot["description"],
        "link": row.snapshot["link"],
        "offers": row.snapshot["offers"],
        "desired_budget": row.snapshot["desired_budget"],
        "permissible_budget": row.snapshot["permissible_budget"],
        "created_at": datetime.fromisoformat(row.snapshot["created_at"]),
        "hiring_percentage": row.snapshot["hiring_percentage"],
    }

    return {
        "id": row.id,
        "external_id": row.external_id,
        "snapshot": snapshot,
        "created_at": row.created_at,
        "refreshed_at": row.refreshed_at,
    }
