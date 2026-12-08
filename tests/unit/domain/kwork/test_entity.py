import pytest

from kworktracker.domain.common.exception import DomainRuleViolationError
from kworktracker.domain.kwork.exception import KworkProjectRuleViolationError
from tests.const import FIXED_AWARE_DT
from tests.factory.kwork import (
    FetchedProjectSnapshotFactory,
    KworkProjectFactory,
    KworkProjectSnapshotFactory,
)


class TestKworkProjectSync:
    def test_sync_data_and_refresh(
        self,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build(
            fetched=FetchedProjectSnapshotFactory.build(
                external_id=1,
                snapshot=KworkProjectSnapshotFactory.build(name="Original name"),
            )
        )

        fetched = FetchedProjectSnapshotFactory.build(
            external_id=1,
            snapshot=KworkProjectSnapshotFactory.build(name="New name"),
        )

        # Act
        project.sync(now=FIXED_AWARE_DT, fetched=fetched)

        # Assert
        assert project.snapshot == fetched.snapshot
        assert project.refreshed_at == FIXED_AWARE_DT

    def test_reject_data_with_different_id(
        self,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build(
            fetched=FetchedProjectSnapshotFactory.build(
                external_id=1,
                snapshot=KworkProjectSnapshotFactory.build(),
            )
        )
        fetched = FetchedProjectSnapshotFactory.build(
            external_id=2,
            snapshot=KworkProjectSnapshotFactory.build(),
        )

        # Act & Assert
        with pytest.raises(KworkProjectRuleViolationError) as e:
            project.sync(now=FIXED_AWARE_DT, fetched=fetched)

        assert isinstance(e.value, DomainRuleViolationError)
