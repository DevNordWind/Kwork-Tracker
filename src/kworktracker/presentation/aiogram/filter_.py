from typing import override

from aiogram.filters import Filter
from aiogram.types import TelegramObject, User
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.domain.user.port import UserAdminsProvider


class IsAdminFilter(Filter):
    @override
    @inject
    # pyrefly: ignore[bad-override-mutable-attribute]
    async def __call__(
        self,
        event: TelegramObject,
        admins_provider: FromDishka[UserAdminsProvider],
        event_from_user: User | None = None,
    ) -> bool:
        if event_from_user is None:
            return False

        return event_from_user.id in admins_provider.get()
