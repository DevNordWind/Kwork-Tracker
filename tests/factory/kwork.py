from uuid import uuid7

from polyfactory.factories import DataclassFactory
from polyfactory.fields import Use

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime
from kworktracker.domain.kwork.entity import KworkProject
from kworktracker.domain.kwork.value_object import (
    FetchedProjectSnapshot,
    KworkProjectId,
    KworkProjectSnapshot,
)
from tests.const import FIXED_AWARE_DT


class KworkProjectSnapshotFactory(DataclassFactory[KworkProjectSnapshot]):
    created_at = FIXED_AWARE_DT


class FetchedProjectSnapshotFactory(DataclassFactory[FetchedProjectSnapshot]):
    external_id = 1
    snapshot = Use(KworkProjectSnapshotFactory.build)


class KworkProjectFactory:
    @classmethod
    def build(
        cls,
        project_id: KworkProjectId | None = None,
        fetched: FetchedProjectSnapshot | None = None,
        created_at: TzAwareDatetime = FIXED_AWARE_DT,
        refreshed_at: TzAwareDatetime | None = None,
    ) -> KworkProject:
        if fetched is None:
            fetched = FetchedProjectSnapshotFactory.build()

        return KworkProject(
            project_id=project_id or KworkProjectId(uuid7()),
            external_id=fetched.external_id,
            snapshot=fetched.snapshot,
            created_at=created_at,
            refreshed_at=refreshed_at,
        )
