from kworktracker.domain.common.entity import Entity
from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime

from .enums import UserRole
from .value_object import TelegramId, UserId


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
