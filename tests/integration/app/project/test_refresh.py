import pytest

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.kwork.cmd.refresh import (
    RefreshKworkProjectCmd,
)
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.domain.kwork.exception import (
    KworkProjectNotFoundError,
    KworkProjectPermissionDeniedError,
)
from kworktracker.domain.kwork.value_object import (
    KworkProjectId,
)
from kworktracker.domain.user.enums import UserRole
from tests.factory.kwork import (
    FetchedProjectSnapshotFactory,
    KworkProjectFactory,
)
from tests.integration.app.project.factory import (
    DEFAULT_FETCHED,
    RefreshKworkProjectFactory,
)
from tests.integration.fake import FakeActorProvider


class TestRefreshKworkProjectHappyPath:
    async def test_refresh_project(
        self,
        refresh_factory: RefreshKworkProjectFactory,
        session: DatabaseSession,
        project_repo: KworkProjectRepo,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build(
            fetched=FetchedProjectSnapshotFactory.build()
        )
        project_id = project.id
        external_id = project.external_id
        await project_repo.add(project)
        await session.commit()

        sut = refresh_factory.make()

        # Act
        await sut(RefreshKworkProjectCmd(external_id=external_id))

        # Assert
        refreshed_project = await project_repo.get(
            project_id=KworkProjectId(project_id)
        )
        assert refreshed_project is not None
        assert refreshed_project.snapshot == DEFAULT_FETCHED.snapshot


class TestRefreshKworkProjectNegativePath:
    async def test_raises_on_not_found(
        self,
        refresh_factory: RefreshKworkProjectFactory,
    ) -> None:
        # Arrange
        external_id = 123
        sut = refresh_factory.make()

        # Act & Assert
        with pytest.raises(KworkProjectNotFoundError):
            await sut(RefreshKworkProjectCmd(external_id))

    async def test_raises_on_forbidden_actor(
        self,
        refresh_factory: RefreshKworkProjectFactory,
        project_repo: KworkProjectRepo,
        session: DatabaseSession,
    ) -> None:
        # Arrange
        project = KworkProjectFactory.build(
            fetched=FetchedProjectSnapshotFactory.build()
        )
        external_id = project.external_id
        await project_repo.add(project)
        await session.commit()
        sut = refresh_factory.make(
            actor_provider=FakeActorProvider.make_with_user(user_role=UserRole.STRANGER)
        )

        # Act & Assert
        with pytest.raises(KworkProjectPermissionDeniedError):
            await sut(RefreshKworkProjectCmd(external_id))
