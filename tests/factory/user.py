import random
from uuid import uuid7

from kworktracker.domain.common.tz_aware_dt.value_object import TzAwareDatetime
from kworktracker.domain.user.entity import User
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.value_object import TelegramId, UserId
from tests.const import FIXED_AWARE_DT


class UserFactory:
    @classmethod
    def build(
        cls,
        user_id: UserId | None = None,
        telegram_id: TelegramId | None = None,
        role: UserRole = UserRole.ADMIN,
        reg_at: TzAwareDatetime = FIXED_AWARE_DT,
        is_bot_banned: bool = False,  # noqa: FBT001, FBT002
    ) -> User:
        return User(
            user_id=user_id or UserId(uuid7()),
            telegram_id=telegram_id or TelegramId(random.randint(1, 9999999)),  # noqa: S311
            role=role,
            reg_at=reg_at,
            is_bot_banned=is_bot_banned,
        )
