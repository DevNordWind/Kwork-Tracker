from kworktracker.domain.entity.user import User
from kworktracker.domain.enums.user import UserRole
from kworktracker.domain.port.clock import Clock
from kworktracker.domain.port.user import UserAdminsProvider
from kworktracker.domain.port.uuid_provider import UUIDProvider
from kworktracker.domain.value_object.user import TelegramId, UserId


class UserFactory:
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

        return User(
            user_id=UserId(self._uuid_provider()),
            telegram_id=telegram_id,
            role=UserRole.ADMIN if telegram_id in admins else UserRole.STRANGER,
            reg_at=self._clock.now(),
        )
