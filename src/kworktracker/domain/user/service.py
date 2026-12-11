from kworktracker.domain.common.port import Clock, UUIDProvider

from .entity import User
from .enums import UserRole
from .port import UserAdminsProvider
from .value_object import TelegramId, UserId


class UserService:
    def __init__(
        self,
        clock: Clock,
        uuid_provider: UUIDProvider,
        admins_provider: UserAdminsProvider,
    ) -> None:
        self._clock = clock
        self._uuid_provider = uuid_provider
        self._admins_provider = admins_provider

    def make(self, telegram_id: TelegramId) -> User:
        admins = self._admins_provider.get()

        return User.make(
            user_id=UserId(self._uuid_provider()),
            telegram_id=telegram_id,
            role=UserRole.ADMIN if telegram_id in admins else UserRole.STRANGER,
            reg_at=self._clock.now(),
        )

    def sync(self, user: User) -> None:
        admins = self._admins_provider.get()

        user.sync(
            now=self._clock.now(),
            new_role=UserRole.ADMIN
            if user.telegram_id in admins
            else UserRole.STRANGER,
        )
