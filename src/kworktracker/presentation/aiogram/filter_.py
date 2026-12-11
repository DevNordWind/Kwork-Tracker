from typing import override

from aiogram.filters import Filter
from aiogram.types import TelegramObject
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.domain.common.value_object import UserActor
from kworktracker.domain.user.enums import UserRole


class RoleFilter(Filter):
    def __init__(self, required_role: UserRole = UserRole.ADMIN) -> None:
        self._required_role = required_role

    @override
    @inject
    # pyrefly: ignore[bad-override-mutable-attribute]
    async def __call__(
        self,
        event: TelegramObject,
        user_actor: FromDishka[UserActor],
    ) -> bool:
        return user_actor.role == self._required_role
