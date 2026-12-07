from dataclasses import dataclass
from datetime import timedelta
from typing import Final
from uuid import UUID

from kworktracker.app.common.port import DatabaseSession, NotificationService
from kworktracker.app.common.port.notification import Notification
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.enums.user import UserRole
from kworktracker.domain.factory.kwork import KworkProjectFactory
from kworktracker.domain.port.clock import Clock
from kworktracker.domain.value_object.kwork import FetchedProjectSnapshot

NOTIFICATION_FRESHNESS: Final[timedelta] = timedelta(minutes=5)


@dataclass(slots=True, frozen=True)
class NewProjectNotification(Notification):
    project: FetchedProjectSnapshot


@dataclass(slots=True, frozen=True)
class RefreshKworkProjectCmd:
    fetched: FetchedProjectSnapshot


class RefreshKworkProject:
    def __init__(
        self,
        project_repo: KworkProjectRepo,
        project_factory: KworkProjectFactory,
        user_repo: UserRepo,
        session: DatabaseSession,
        notification: NotificationService,
        clock: Clock,
    ) -> None:
        self._project_repo = project_repo
        self._project_factory = project_factory
        self._user_repo = user_repo
        self._session = session
        self._notification = notification
        self._clock = clock

    async def __call__(self, cmd: RefreshKworkProjectCmd) -> UUID | None:
        current_project = await self._project_repo.get_by_external_id(
            external_id=cmd.fetched.external_id
        )

        if current_project is not None:
            current_project.sync(now=self._clock.now(), fetched=cmd.fetched)
            await self._session.commit()
            return None

        new_project = self._project_factory.make(fetched=cmd.fetched)
        new_project_id = new_project.id
        await self._project_repo.add(project=new_project)
        await self._session.commit()

        if (
            cmd.fetched.snapshot.created_at.value + NOTIFICATION_FRESHNESS
            <= self._clock.now().value
        ):
            return new_project_id

        users = await self._user_repo.get_by_role(
            role=UserRole.ADMIN,
        )

        await self._notification.send_many(
            user_ids=[user.id for user in users],
            notification=NewProjectNotification(project=cmd.fetched),
        )

        return new_project_id
