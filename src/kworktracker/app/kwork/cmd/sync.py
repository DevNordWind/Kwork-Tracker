from dataclasses import dataclass
from datetime import timedelta
from typing import Final
from uuid import UUID

from kworktracker.app.common.port import (
    ActorProvider,
    DatabaseSession,
    NotificationService,
)
from kworktracker.app.common.port.notification import Notification
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.port import Clock, UUIDProvider
from kworktracker.domain.kwork.entity import KworkProject
from kworktracker.domain.kwork.policy import KworkProjectAccessPolicy
from kworktracker.domain.kwork.value_object import (
    FetchedProjectSnapshot,
    KworkProjectId,
)
from kworktracker.domain.user.enums import UserRole

NOTIFICATION_FRESHNESS: Final[timedelta] = timedelta(minutes=5)


@dataclass(slots=True, frozen=True)
class NewProjectNotification(Notification):
    project: FetchedProjectSnapshot


@dataclass(slots=True, frozen=True)
class SyncKworkProjectCmd:
    fetched: FetchedProjectSnapshot


class SyncKworkProject:
    def __init__(
        self,
        project_repo: KworkProjectRepo,
        user_repo: UserRepo,
        session: DatabaseSession,
        notification: NotificationService,
        clock: Clock,
        uuid_provider: UUIDProvider,
        actor_provider: ActorProvider,
    ) -> None:
        self._project_repo = project_repo
        self._user_repo = user_repo
        self._session = session
        self._notification = notification
        self._clock = clock
        self._uuid_provider = uuid_provider
        self._actor_provider = actor_provider

    async def __call__(self, cmd: SyncKworkProjectCmd) -> UUID | None:
        KworkProjectAccessPolicy.ensure_can_sync(actor=await self._actor_provider.get())

        current_project = await self._project_repo.get_by_external_id(
            external_id=cmd.fetched.external_id
        )

        if current_project is not None:
            current_project.sync(now=self._clock.now(), fetched=cmd.fetched)
            await self._session.commit()
            return None

        new_project = KworkProject.make(
            project_id=KworkProjectId(self._uuid_provider()),
            fetched=cmd.fetched,
            created_at=self._clock.now(),
        )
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
