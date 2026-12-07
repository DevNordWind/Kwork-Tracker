from kworktracker.domain.entity.common import Entity
from kworktracker.domain.enums.user import UserRole
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime
from kworktracker.domain.value_object.user import TelegramId, UserId


class User(Entity[UserId]):
    def __init__(
        self,
        user_id: UserId,
        telegram_id: TelegramId,
        role: UserRole,
        reg_at: TzAwareDatetime,
    ) -> None:
        super().__init__(
            ident=user_id,
        )
        self._telegram_id = telegram_id
        self._role = role
        self._reg_at = reg_at

    @property
    def role(self) -> UserRole:
        return self._role

    @property
    def telegram_id(self) -> TelegramId:
        return self._telegram_id

    @property
    def reg_at(self) -> TzAwareDatetime:
        return self._reg_at
