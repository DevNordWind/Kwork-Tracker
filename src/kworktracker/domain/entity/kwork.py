from kworktracker.domain.exception.kwork import KworkProjectRuleViolationError
from kworktracker.domain.value_object.kwork import KworkProjectData, KworkProjectId
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime

from .common import Entity


class KworkProject(Entity[KworkProjectId]):
    def __init__(
        self,
        project_id: KworkProjectId,
        data: KworkProjectData,
        created_at: TzAwareDatetime,
        *,
        refreshed_at: TzAwareDatetime | None = None,
    ) -> None:
        super().__init__(ident=project_id)
        self._data = data

        self._created_at = created_at
        self._refreshed_at = refreshed_at

    @classmethod
    def make(
        cls,
        project_id: KworkProjectId,
        data: KworkProjectData,
        created_at: TzAwareDatetime,
    ) -> KworkProject:
        return KworkProject(project_id=project_id, data=data, created_at=created_at)

    @property
    def created_at(self) -> TzAwareDatetime:
        return self._created_at

    @property
    def refreshed_at(self) -> TzAwareDatetime | None:
        return self._refreshed_at

    @property
    def data(self) -> KworkProjectData:
        return self._data

    def sync_data(self, new_data: KworkProjectData, now: TzAwareDatetime) -> None:
        if self._data.id != new_data.id:
            raise KworkProjectRuleViolationError(
                rule="New KworkProjectData must have the same id", action="sync_data"
            )

        self._data = new_data
        self._refreshed_at = now
