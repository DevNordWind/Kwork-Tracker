import logging

from aiogram import Router
from aiogram.types import ErrorEvent, Message
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.presentation.port.text import Text

logger = logging.getLogger(__name__)


def make_error_router() -> Router:
    router = Router()

    @router.error()
    @inject
    async def on_error(event: ErrorEvent, t: FromDishka[Text]) -> Message | bool | None:
        logger.error(
            "Exception while processing update",
            exc_info=event.exception,
        )
        if event.update.message:
            message = event.update.message
            return await message.reply(text=t("error"))
        if event.update.callback_query:
            callback = event.update.callback_query
            return await callback.answer(text=t("error.call"))

        return None

    return router
