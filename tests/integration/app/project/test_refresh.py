from datetime import timedelta

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.kwork.cmd.refresh import (
    NOTIFICATION_FRESHNESS,
    RefreshKworkProjectCmd,
)
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.value_object.kwork import (
    FetchedProjectSnapshot,
    KworkProjectId,
)
from tests.const import FIXED_AWARE_DT
from tests.factory.kwork import (
    FetchedProjectSnapshotFactory,
    KworkProjectFactory,
    KworkProjectSnapshotFactory,
)
from tests.factory.user import UserFactory
from tests.stub import StubClock

from .factory import RerfreshKworkProjectFactory


class TestRefreshKworkProjectHappyPath:
    async def test_creates_new_project_and_send_notifications(
        self,
        refresh_factory: RerfreshKworkProjectFactory,
        user_repo: UserRepo,
        session: DatabaseSession,
        project_repo: KworkProjectRepo,
    ) -> None:
        # Arrange
        admin = UserFactory.build()
        await user_repo.add(admin)
        await session.commit()

        fetched: FetchedProjectSnapshot = FetchedProjectSnapshotFactory.build()
        sut = refresh_factory.make()

        # Act
        project_id = await sut(RefreshKworkProjectCmd(fetched=fetched))

        # Assert
        assert project_id is not None
        refreshed_project = await project_repo.get(
            project_id=KworkProjectId(project_id)
        )
        assert refreshed_project is not None
        assert refreshed_project.snapshot == fetched.snapshot
        assert refreshed_project.created_at == FIXED_AWARE_DT

        refresh_factory.notification.send_many.assert_called_once()

    async def test_creates_new_project_and_does_not_send_notifications_on_old_data(
        self,
        refresh_factory: RerfreshKworkProjectFactory,
        user_repo: UserRepo,
        session: DatabaseSession,
        project_repo: KworkProjectRepo,
    ) -> None:
        # Arrange
        admin = UserFactory.build()
        await user_repo.add(admin)
        await session.commit()

        fetched: FetchedProjectSnapshot = FetchedProjectSnapshotFactory.build()
        now = FIXED_AWARE_DT.with_offset(
            offset=NOTIFICATION_FRESHNESS + timedelta(minutes=1)
        )
        sut = refresh_factory.make(clock=StubClock(now=now.value))

        # Act
        project_id = await sut(RefreshKworkProjectCmd(fetched=fetched))

        # Assert
        assert project_id is not None
        refreshed_project = await project_repo.get(
            project_id=KworkProjectId(project_id)
        )
        assert refreshed_project is not None
        assert refreshed_project.snapshot == fetched.snapshot
        assert refreshed_project.created_at == now

        refresh_factory.notification.send_many.assert_not_called()

    async def test_just_sync_data_if_project_already_exists(
        self,
        refresh_factory: RerfreshKworkProjectFactory,
        user_repo: UserRepo,
        session: DatabaseSession,
        project_repo: KworkProjectRepo,
    ) -> None:
        # Arrange
        admin = UserFactory.build()
        await user_repo.add(admin)
        current_fetched = FetchedProjectSnapshotFactory.build(
            external_id=1,
            snapshot=KworkProjectSnapshotFactory.build(name="Original name"),
        )
        current_project = KworkProjectFactory.build(fetched=current_fetched)
        current_project_id = current_project.id
        await project_repo.add(current_project)

        await session.commit()

        new_fetched = FetchedProjectSnapshotFactory.build(
            external_id=1, snapshot=KworkProjectSnapshotFactory.build(name="New name")
        )
        now = FIXED_AWARE_DT.with_offset(
            offset=NOTIFICATION_FRESHNESS + timedelta(minutes=1)
        )
        sut = refresh_factory.make(clock=StubClock(now=now.value))

        # Act
        project_id = await sut(RefreshKworkProjectCmd(fetched=new_fetched))

        # Assert
        assert project_id is None
        refreshed_project = await project_repo.get(
            project_id=KworkProjectId(current_project_id)
        )
        assert refreshed_project is not None
        assert refreshed_project.snapshot == new_fetched.snapshot
        assert refreshed_project.refreshed_at == now

        refresh_factory.notification.send_many.assert_not_called()
