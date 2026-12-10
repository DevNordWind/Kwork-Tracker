from dataclasses import dataclass

from kworktracker.app.common.port import ActorProvider, DatabaseSession
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.common.port import Clock
from kworktracker.domain.user.exception import UserNotFoundError
from kworktracker.domain.user.policy import UserAccessPolicy
from kworktracker.domain.user.value_object import TelegramId


@dataclass(slots=True, frozen=True)
class MarkBotBannedCmd:
    telegram_id: int


class MarkBotBanned:
    def __init__(
        self,
        user_repo: UserRepo,
        actor_provider: ActorProvider,
        session: DatabaseSession,
        clock: Clock,
    ) -> None:
        self._user_repo = user_repo
        self._actor_provider = actor_provider
        self._session = session
        self._clock = clock

    async def __call__(self, cmd: MarkBotBannedCmd) -> None:
        UserAccessPolicy.ensure_can_mark_bot_banned(
            actor=await self._actor_provider.get()
        )

        user = await self._user_repo.get_by_telegram_id(
            telegram_id=TelegramId(cmd.telegram_id)
        )
        if user is None:
            raise UserNotFoundError(ident=TelegramId(cmd.telegram_id))

        user.mark_bot_banned(now=self._clock.now())
        await self._session.commit()
