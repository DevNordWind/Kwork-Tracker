from dataclasses import dataclass, field
from typing import Final
from unittest.mock import NonCallableMagicMock, create_autospec
from uuid import uuid7

from kworktracker.app.common.port import ActorProvider, DatabaseSession
from kworktracker.app.common.port.notification import NotificationService
from kworktracker.app.kwork.cmd.refresh import RefreshKworkProject
from kworktracker.app.kwork.cmd.sync import SyncKworkProject
from kworktracker.app.kwork.port.data_provider import KworkProjectDataProvider
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.port import Clock, UUIDProvider
from kworktracker.domain.kwork.value_object import FetchedProjectSnapshot
from tests.const import FIXED_DATETIME
from tests.factory.kwork import (
    FetchedProjectSnapshotFactory,
    KworkProjectSnapshotFactory,
)
from tests.integration.fake import FakeActorProvider
from tests.stub import StubClock

DEFAULT_FETCHED: Final[FetchedProjectSnapshot] = FetchedProjectSnapshotFactory.build(
    external_id=1, snapshot=KworkProjectSnapshotFactory.build(name="New name")
)


def make_notification_mock() -> NonCallableMagicMock:
    notification = create_autospec(spec=NotificationService, instance=True)
    notification.send_many.return_value = None

    return notification


def make_data_provider_mock(
    return_value: FetchedProjectSnapshot = DEFAULT_FETCHED,
) -> NonCallableMagicMock:
    data_provider = create_autospec(spec=KworkProjectDataProvider, instance=True)
    data_provider.fetch.return_value = return_value

    return data_provider


@dataclass(slots=True)
class SyncKworkProjectFactory:
    project_repo: KworkProjectRepo
    user_repo: UserRepo
    session: DatabaseSession
    notification: NonCallableMagicMock = field(default_factory=make_notification_mock)
    clock: Clock = field(default=StubClock(now=FIXED_DATETIME))
    uuid_provider: UUIDProvider = field(default=uuid7)
    actor_provider: ActorProvider = field(
        default_factory=FakeActorProvider.make_with_user
    )

    def make(
        self,
        notification: NonCallableMagicMock | None = None,
        clock: Clock | None = None,
        uuid_provider: UUIDProvider | None = None,
        actor_provider: ActorProvider | None = None,
    ) -> SyncKworkProject:
        return SyncKworkProject(
            project_repo=self.project_repo,
            user_repo=self.user_repo,
            session=self.session,
            notification=notification or self.notification,
            clock=clock or self.clock,
            uuid_provider=uuid_provider or self.uuid_provider,
            actor_provider=actor_provider or self.actor_provider,
        )


@dataclass(slots=True)
class RefreshKworkProjectFactory:
    project_repo: KworkProjectRepo
    session: DatabaseSession
    actor_provider: ActorProvider = field(
        default_factory=FakeActorProvider.make_with_user
    )
    data_provider: KworkProjectDataProvider = field(
        default_factory=make_data_provider_mock
    )
    clock: Clock = field(default=StubClock(now=FIXED_DATETIME))

    def make(
        self,
        clock: Clock | None = None,
        data_provider: KworkProjectDataProvider | None = None,
        actor_provider: ActorProvider | None = None,
    ) -> RefreshKworkProject:
        return RefreshKworkProject(
            project_repo=self.project_repo,
            session=self.session,
            clock=clock or self.clock,
            data_provider=data_provider or self.data_provider,
            actor_provider=actor_provider or self.actor_provider,
        )
