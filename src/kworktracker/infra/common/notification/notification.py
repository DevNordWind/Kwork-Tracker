import asyncio
from asyncio import Semaphore
from collections.abc import Sequence
from typing import override

from aiogram.types import InlineKeyboardMarkup
from dishka import AsyncContainer
from taskiq import AsyncBroker

from kworktracker.app.common.port import NotificationService
from kworktracker.app.common.port.notification import Notification
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.value_object import TelegramId, UserId
from kworktracker.infra.common.notification.renderer.registry import RendererRegistry
from kworktracker.presentation.port.text import Text
from kworktracker.presentation.taskiq.notification import (
    SEND_NOTIFICATION_TASK_NAME,
    SendNotificationTask,
)


class TaskIqTelegramNotification(NotificationService):
    def __init__(
        self,
        broker: AsyncBroker,
        renderer: RendererRegistry,
        app_container: AsyncContainer,
        text: Text,
        *,
        concurrency_limit: int = 200,
    ) -> None:
        task = broker.find_task(SEND_NOTIFICATION_TASK_NAME)
        if task is None:
            msg = (
                "Can't initialize TaskIqTelegramNotification: "
                f"task {SEND_NOTIFICATION_TASK_NAME} unregistered"
            )
            raise RuntimeError(msg)

        self._task: SendNotificationTask = task
        self._renderer = renderer
        self._container = app_container
        self._text = text

        self._sem = Semaphore(concurrency_limit)

    @override
    async def send(
        self,
        user_id: UserId,
        notification: Notification,
    ) -> None:
        await self._send(user_ids=[user_id], notification=notification)

    @override
    async def send_many(
        self,
        user_ids: Sequence[UserId],
        notification: Notification,
    ) -> None:
        await self._send(user_ids=user_ids, notification=notification)

    async def _send(
        self,
        user_ids: Sequence[UserId],
        notification: Notification,
    ) -> None:
        async with self._container() as scope:
            repo = await scope.get(UserRepo)
            users = await repo.get_by_ids(user_ids=user_ids, is_bot_banned=False)

        telegram_ids = [user.telegram_id for user in users]
        rendered = self._renderer.render(notification=notification)

        async def _kiq(
            telegram_id: TelegramId, text: str, markup: InlineKeyboardMarkup | None
        ) -> None:
            async with self._sem:
                await self._task.kiq(telegram_id, text, markup)

        await asyncio.gather(
            *(
                _kiq(telegram_id, rendered.text, rendered.markup)
                for telegram_id in telegram_ids
            )
        )
