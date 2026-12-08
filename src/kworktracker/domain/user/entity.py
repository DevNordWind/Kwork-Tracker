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
        *,
        refreshed_at: TzAwareDatetime | None = None,
        is_bot_banned: bool = False,
    ) -> None:
        super().__init__(
            ident=user_id,
        )
        self._telegram_id = telegram_id
        self._role = role
        self._reg_at = reg_at
        self._is_bot_banned = is_bot_banned
        self._refreshed_at = refreshed_at

    @classmethod
    def make(
        cls,
        user_id: UserId,
        telegram_id: TelegramId,
        role: UserRole,
        reg_at: TzAwareDatetime,
    ) -> User:
        return User(user_id=user_id, telegram_id=telegram_id, role=role, reg_at=reg_at)

    @property
    def role(self) -> UserRole:
        return self._role

    @property
    def telegram_id(self) -> TelegramId:
        return self._telegram_id

    @property
    def is_bot_banned(self) -> bool:
        return self._is_bot_banned

    @property
    def reg_at(self) -> TzAwareDatetime:
        return self._reg_at

    @property
    def refreshed_at(self) -> TzAwareDatetime | None:
        return self._refreshed_at

    def mark_bot_banned(self, now: TzAwareDatetime) -> None:
        if self._is_bot_banned:
            return

        self._is_bot_banned = True
        self._refreshed_at = now

    def sync(self, now: TzAwareDatetime, new_role: UserRole) -> None:
        is_changed: bool = False

        if self._is_bot_banned:
            self._is_bot_banned = False
            is_changed = True

        if self._role != new_role:
            self._role = new_role
            is_changed = True

        if is_changed:
            self._refreshed_at = now
