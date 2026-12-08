from kworktracker.domain.exception.kwork import KworkProjectRuleViolationError
from kworktracker.domain.value_object.kwork import (
    FetchedProjectSnapshot,
    KworkProjectExternalId,
    KworkProjectId,
    KworkProjectSnapshot,
)
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime

from .common import Entity


class KworkProject(Entity[KworkProjectId]):
    def __init__(
        self,
        project_id: KworkProjectId,
        external_id: KworkProjectExternalId,
        snapshot: KworkProjectSnapshot,
        created_at: TzAwareDatetime,
        *,
        refreshed_at: TzAwareDatetime | None = None,
    ) -> None:
        super().__init__(ident=project_id)
        self._external_id = external_id
        self._snapshot = snapshot

        self._created_at = created_at
        self._refreshed_at = refreshed_at

    @classmethod
    def make(
        cls,
        project_id: KworkProjectId,
        fetched: FetchedProjectSnapshot,
        created_at: TzAwareDatetime,
    ) -> KworkProject:
        return KworkProject(
            project_id=project_id,
            snapshot=fetched.snapshot,
            external_id=fetched.external_id,
            created_at=created_at,
        )

    @property
    def external_id(self) -> KworkProjectExternalId:
        return self._external_id

    @property
    def snapshot(self) -> KworkProjectSnapshot:
        return self._snapshot

    @property
    def created_at(self) -> TzAwareDatetime:
        return self._created_at

    @property
    def refreshed_at(self) -> TzAwareDatetime | None:
        return self._refreshed_at

    def sync(self, fetched: FetchedProjectSnapshot, now: TzAwareDatetime) -> None:
        if self._external_id != fetched.external_id:
            raise KworkProjectRuleViolationError(
                rule="New KworkProjectSnapshot must have the same id", action="sync"
            )

        self._snapshot = fetched.snapshot
        self._refreshed_at = now
