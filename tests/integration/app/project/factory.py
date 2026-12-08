from dataclasses import dataclass, field
from unittest.mock import NonCallableMagicMock, create_autospec
from uuid import uuid7

from kworktracker.app.common.port import ActorProvider, DatabaseSession
from kworktracker.app.common.port.notification import NotificationService
from kworktracker.app.kwork.cmd.sync import SyncKworkProject
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.port import Clock, UUIDProvider
from tests.const import FIXED_DATETIME
from tests.integration.fake import FakeActorProvider
from tests.stub import StubClock


def make_notification_mock() -> NonCallableMagicMock:
    notification = create_autospec(spec=NotificationService, instance=True)
    notification.send_many.return_value = None

    return notification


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
