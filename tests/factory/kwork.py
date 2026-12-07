from uuid import uuid7

from polyfactory.factories import DataclassFactory

from kworktracker.domain.entity.kwork import KworkProject
from kworktracker.domain.value_object.kwork import KworkProjectData, KworkProjectId
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime
from tests.const import FIXED_AWARE_DT


class KworkProjectDataFactory(DataclassFactory[KworkProjectData]):
    id = 123

    created_at = FIXED_AWARE_DT


class KworkProjectFactory:
    @classmethod
    def build(
        cls,
        project_id: KworkProjectId | None = None,
        data: KworkProjectData | None = None,
        created_at: TzAwareDatetime = FIXED_AWARE_DT,
        refreshed_at: TzAwareDatetime | None = None,
    ) -> KworkProject:
        return KworkProject(
            project_id=project_id or KworkProjectId(uuid7()),
            data=data or KworkProjectDataFactory.build(),
            created_at=created_at,
            refreshed_at=refreshed_at,
        )
