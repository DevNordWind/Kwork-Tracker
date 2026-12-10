import asyncio
import logging
from typing import Final

from aiogram import Bot
from aiogram.exceptions import (
    TelegramForbiddenError,
    TelegramNetworkError,
    TelegramRetryAfter,
    TelegramServerError,
)
from aiogram.types import InlineKeyboardMarkup
from dishka import FromDishka
from dishka.integrations.taskiq import inject
from taskiq import AsyncBroker

from kworktracker.app.kwork.cmd.mark_bot_banned import MarkBotBanned, MarkBotBannedCmd
from kworktracker.infra.common.notification.notification import (
    SEND_NOTIFICATION_TASK_NAME,
)

logger = logging.getLogger(__name__)


_MAX_INLINE_FLOOD_WAIT: Final = 30


def register_notification_tasks(broker: AsyncBroker) -> None:
    @broker.task(
        task_name=SEND_NOTIFICATION_TASK_NAME,
        retry_on_error=True,
        max_retries=5,
        delay=2,
        use_jitter=True,
        use_delay_exponent=True,
        types_of_exceptions=[
            TelegramNetworkError,
            TelegramServerError,
            TelegramRetryAfter,
        ],
    )
    @inject(patch_module=True)
    async def send(
        chat_id: int,
        text: str,
        markup: InlineKeyboardMarkup | None,
        bot: FromDishka[Bot],
        handler: FromDishka[MarkBotBanned],
    ) -> None:
        try:
            try:
                await bot.send_message(chat_id=chat_id, text=text, reply_markup=markup)
            except TelegramRetryAfter as e:
                if e.retry_after > _MAX_INLINE_FLOOD_WAIT:
                    raise
                await asyncio.sleep(e.retry_after)
                await bot.send_message(chat_id=chat_id, text=text, reply_markup=markup)
        except TelegramForbiddenError:
            logger.warning("Chat %s is unavailable, dropping notification", chat_id)
            await handler(MarkBotBannedCmd(telegram_id=chat_id))
