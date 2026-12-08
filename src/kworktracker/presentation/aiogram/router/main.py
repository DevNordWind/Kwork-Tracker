from contextlib import suppress

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
)
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.app.user.cmd.register import RegisterUser, RegisterUserCmd
from kworktracker.domain.user.exception import UserAlreadyExistsError
from kworktracker.presentation.port.text import Text


def make_main_router() -> Router:
    router = Router()

    @router.message(CommandStart())
    @inject
    async def on_start(
        msg: Message, handler: FromDishka[RegisterUser], t: FromDishka[Text]
    ) -> Message | None:
        if msg.from_user is None:
            return None

        with suppress(UserAlreadyExistsError):
            await handler(cmd=RegisterUserCmd(telegram_id=msg.from_user.id))

        return await msg.answer(text=t("start-message"))

    @router.message()
    @inject
    async def on_message(msg: Message, t: FromDishka[Text]) -> Message | None:
        return await msg.answer(text=t("start-message"))

    return router
