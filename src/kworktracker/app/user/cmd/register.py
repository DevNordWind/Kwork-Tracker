from dataclasses import dataclass
from uuid import UUID

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.factory import UserFactory
from kworktracker.domain.user.value_object import TelegramId


@dataclass(slots=True, frozen=True)
class RegisterUserCmd:
    telegram_id: int


class RegisterUser:
    def __init__(
        self, user_repo: UserRepo, user_factory: UserFactory, session: DatabaseSession
    ) -> None:
        self._user_repo = user_repo
        self._user_factory = user_factory
        self._session = session

    async def __call__(self, cmd: RegisterUserCmd) -> UUID:
        user = self._user_factory.make(telegram_id=TelegramId(cmd.telegram_id))
        user_id = user.id
        await self._user_repo.add(user=user)
        await self._session.commit()

        return user_id
