import random
from uuid import uuid7

from kworktracker.domain.entity.user import User
from kworktracker.domain.enums.user import UserRole
from kworktracker.domain.value_object.tz_aware_dt import TzAwareDatetime
from kworktracker.domain.value_object.user import TelegramId, UserId
from tests.const import FIXED_AWARE_DT


class UserFactory:
    @classmethod
    def build(
        cls,
        user_id: UserId | None = None,
        telegram_id: TelegramId | None = None,
        role: UserRole = UserRole.ADMIN,
        reg_at: TzAwareDatetime = FIXED_AWARE_DT,
    ) -> User:
        return User(
            user_id=user_id or UserId(uuid7()),
            telegram_id=telegram_id or TelegramId(random.randint(1, 9999999)),  # noqa: S311
            role=role,
            reg_at=reg_at,
        )
