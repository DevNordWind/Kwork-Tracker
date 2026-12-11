from typing import Final

from sqlalchemy import DateTime, bindparam, select, type_coerce
from sqlalchemy.dialects.postgresql import JSONB

from kworktracker.infra.framework.sql_a.table.kwork import project_table

_C = project_table.c
_TZ_DT = DateTime(timezone=True)

_COLUMNS = (
    _C.id,
    _C.external_id,
    type_coerce(_C.snapshot, JSONB).label("snapshot"),
    type_coerce(_C.created_at, _TZ_DT).label("created_at"),
    type_coerce(_C.refreshed_at, _TZ_DT).label("refreshed_at"),
)

BY_ID: Final = select(*_COLUMNS).where(_C.id == bindparam("ident"))
BY_EXTERNAL_ID: Final = select(*_COLUMNS).where(_C.external_id == bindparam("ident"))
