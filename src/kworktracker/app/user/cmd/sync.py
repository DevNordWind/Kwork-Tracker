from dataclasses import dataclass

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.value_object import UserActor
from kworktracker.domain.user.service import UserService
from kworktracker.domain.user.value_object import TelegramId


@dataclass(slots=True, frozen=True)
class SyncUserCmd:
    telegram_id: int


class SyncUser:
    def __init__(
        self, user_repo: UserRepo, user_service: UserService, session: DatabaseSession
    ) -> None:
        self._user_repo = user_repo
        self._user_service = user_service
        self._session = session

    async def __call__(self, cmd: SyncUserCmd) -> UserActor:
        user = await self._user_repo.get_by_telegram_id(
            telegram_id=TelegramId(cmd.telegram_id)
        )
        if user is not None:
            self._user_service.sync(user=user)
            actor = UserActor.from_user(user)
            await self._session.commit()
            return actor

        user = self._user_service.make(telegram_id=TelegramId(cmd.telegram_id))
        actor = UserActor.from_user(user)
        await self._user_repo.add(user=user)
        await self._session.commit()

        return actor
