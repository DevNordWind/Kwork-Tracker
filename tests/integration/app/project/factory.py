from dataclasses import dataclass, field
from unittest.mock import NonCallableMagicMock, create_autospec

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.common.port.notification import NotificationService
from kworktracker.app.kwork.cmd.refresh import RefreshKworkProject
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.factory.kwork import KworkProjectFactory
from kworktracker.domain.port.clock import Clock
from tests.const import FIXED_DATETIME
from tests.stub import StubClock


def make_notification_mock() -> NonCallableMagicMock:
    notification = create_autospec(spec=NotificationService, instance=True)
    notification.send_many.return_value = None

    return notification


@dataclass(slots=True)
class RerfreshKworkProjectFactory:
    project_repo: KworkProjectRepo
    project_factory: KworkProjectFactory
    user_repo: UserRepo
    session: DatabaseSession
    notification: NonCallableMagicMock = field(default_factory=make_notification_mock)
    clock: Clock = field(default=StubClock(now=FIXED_DATETIME))

    def make(
        self,
        notification: NonCallableMagicMock | None = None,
        clock: Clock | None = None,
    ) -> RefreshKworkProject:
        self.project_factory._clock = clock or self.clock  # noqa: SLF001

        return RefreshKworkProject(
            project_repo=self.project_repo,
            project_factory=self.project_factory,
            user_repo=self.user_repo,
            session=self.session,
            notification=notification or self.notification,
            clock=clock or self.clock,
        )
