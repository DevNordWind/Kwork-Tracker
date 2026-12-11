import logging

from aiogram import Router
from aiogram.types import ErrorEvent, Message
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.app.common.exception import AppError
from kworktracker.domain.common.exception import DomainError
from kworktracker.presentation.aiogram.util.error_translator import ErrorTranslator

logger = logging.getLogger(__name__)


def make_error_router() -> Router:
    router = Router()

    @router.error()
    @inject
    async def on_error(
        event: ErrorEvent, translator: FromDishka[ErrorTranslator]
    ) -> Message | bool | None:
        if isinstance(event.exception, AppError) or not isinstance(
            event.exception, DomainError
        ):
            logger.error(
                "Exception while processing update",
                exc_info=event.exception,
            )

        if event.update.message:
            message = event.update.message
            return await message.reply(
                text=translator.translate_error(
                    event=message,
                    err=event.exception,
                )
            )
        if event.update.callback_query:
            callback = event.update.callback_query
            return await callback.answer(
                text=translator.translate_error(
                    event=callback,
                    err=event.exception,
                ),
                show_alert=True,
            )

        return None

    return router
