from aiogram import Router
from aiogram.types import (
    Message,
)
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.presentation.aiogram.port import Text


def make_main_router() -> Router:
    router = Router()

    @router.message()
    @inject
    async def on_message(msg: Message, t: FromDishka[Text]) -> Message | None:
        return await msg.answer(text=t("start-message"))

    return router
