import pytest

from kworktracker.domain.exception.common import DomainRuleViolationError
from kworktracker.domain.exception.kwork import KworkProjectRuleViolationError
from tests.const import FIXED_AWARE_DT
from tests.factory.kwork import KworkProjectDataFactory, KworkProjectFactory


class TestKworkProjectSyncData:
    def test_sync_data_andrefresh(
        self,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build(
            data=KworkProjectDataFactory.build(id=1, name="Original name")
        )
        new_data = KworkProjectDataFactory.build(id=1, name="New name")

        # Act
        project.sync_data(now=FIXED_AWARE_DT, new_data=new_data)

        # Assert
        assert project.data == new_data
        assert project.refreshed_at == FIXED_AWARE_DT

    def test_reject_data_with_different_id(
        self,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build(data=KworkProjectDataFactory.build(id=1))
        new_data = KworkProjectDataFactory.build(id=2)

        # Act & Assert
        with pytest.raises(KworkProjectRuleViolationError) as e:
            project.sync_data(now=FIXED_AWARE_DT, new_data=new_data)

        assert isinstance(e.value, DomainRuleViolationError)
