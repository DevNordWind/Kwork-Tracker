import asyncio
from _collections_abc import AsyncIterator
from dataclasses import dataclass
from unittest.mock import AsyncMock, create_autospec

import pytest
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from dishka import AsyncContainer, Provider, Scope, make_async_container
from taskiq import InMemoryBroker

from kworktracker.app.common.port.notification import Notification
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.value_object import TelegramId
from kworktracker.infra.common.notification.notification import (
    TaskIqTelegramNotification,
)
from kworktracker.infra.common.notification.renderer.abc import RenderedMessage
from kworktracker.infra.common.notification.renderer.registry import RendererRegistry
from kworktracker.presentation.port.text import Text
from kworktracker.presentation.taskiq.notification import (
    SEND_NOTIFICATION_TASK_NAME,
)
from tests.factory.user import UserFactory


@dataclass(slots=True, frozen=True)
class DummyNotification(Notification):
    payload: str = "payload"


@dataclass(slots=True)
class SentTasks:
    calls: list[tuple[int, str, InlineKeyboardMarkup | None]]
    in_flight: int = 0
    max_in_flight: int = 0


MARKUP = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="Open", url="https://example.com")]]
)
RENDERED = RenderedMessage(text="rendered text", markup=MARKUP)


@pytest.fixture
async def broker() -> AsyncIterator[InMemoryBroker]:
    broker = InMemoryBroker(await_inplace=True)
    await broker.startup()
    yield broker
    await broker.shutdown()


@pytest.fixture
def sent() -> SentTasks:
    return SentTasks(calls=[])


@pytest.fixture
def registered_broker(broker: InMemoryBroker, sent: SentTasks) -> InMemoryBroker:
    async def send_notification(
        telegram_id: int, text: str, markup: InlineKeyboardMarkup | None
    ) -> None:
        sent.in_flight += 1
        sent.max_in_flight = max(sent.max_in_flight, sent.in_flight)
        await asyncio.sleep(0)
        sent.calls.append((telegram_id, text, markup))
        sent.in_flight -= 1

    broker.register_task(send_notification, task_name=SEND_NOTIFICATION_TASK_NAME)
    return broker


@pytest.fixture
def user_repo() -> AsyncMock:
    return create_autospec(UserRepo, instance=True, spec_set=True)


@pytest.fixture
def renderer() -> AsyncMock:
    registry = create_autospec(RendererRegistry, instance=True, spec_set=True)
    registry.render.return_value = RENDERED
    return registry


@pytest.fixture
async def container(user_repo: AsyncMock) -> AsyncIterator[AsyncContainer]:
    provider = Provider(scope=Scope.REQUEST)
    provider.provide(source=lambda: user_repo, provides=UserRepo)
    container = make_async_container(provider)
    yield container
    await container.close()


@pytest.fixture
def text() -> Text:
    return create_autospec(Text, instance=True)


@pytest.fixture
def sut(
    registered_broker: InMemoryBroker,
    renderer: AsyncMock,
    container: AsyncContainer,
    text: Text,
) -> TaskIqTelegramNotification:
    return TaskIqTelegramNotification(
        broker=registered_broker,
        renderer=renderer,
        app_container=container,
        text=text,
    )


class TestTaskIqTelegramNotificationInit:
    async def test_raises_when_send_task_is_not_registered(
        self,
        broker: InMemoryBroker,
        renderer: AsyncMock,
        container: AsyncContainer,
        text: Text,
    ) -> None:
        with pytest.raises(RuntimeError) as e:
            TaskIqTelegramNotification(
                broker=broker,
                renderer=renderer,
                app_container=container,
                text=text,
            )

        assert SEND_NOTIFICATION_TASK_NAME in str(e.value)


class TestTaskIqTelegramNotificationSendMany:
    async def test_enqueues_rendered_message_for_each_user(
        self,
        sut: TaskIqTelegramNotification,
        user_repo: AsyncMock,
        sent: SentTasks,
    ) -> None:
        users = [
            UserFactory.build(telegram_id=TelegramId(1)),
            UserFactory.build(telegram_id=TelegramId(2)),
            UserFactory.build(telegram_id=TelegramId(3)),
        ]
        user_repo.get_by_ids.return_value = users

        await sut.send_many(
            user_ids=[user.id for user in users],
            notification=DummyNotification(),
        )

        assert sorted(sent.calls, key=lambda call: call[0]) == [
            (1, RENDERED.text, MARKUP),
            (2, RENDERED.text, MARKUP),
            (3, RENDERED.text, MARKUP),
        ]

    async def test_loads_users_by_given_ids(
        self,
        sut: TaskIqTelegramNotification,
        user_repo: AsyncMock,
    ) -> None:
        users = [UserFactory.build(), UserFactory.build()]
        user_ids = [user.id for user in users]
        user_repo.get_by_ids.return_value = users

        await sut.send_many(user_ids=user_ids, notification=DummyNotification())

        user_repo.get_by_ids.assert_awaited_once_with(user_ids=user_ids)

    async def test_renders_notification_once_for_all_users(
        self,
        sut: TaskIqTelegramNotification,
        user_repo: AsyncMock,
        renderer: AsyncMock,
    ) -> None:
        users = [UserFactory.build() for _ in range(3)]
        notification = DummyNotification()
        user_repo.get_by_ids.return_value = users

        await sut.send_many(
            user_ids=[user.id for user in users], notification=notification
        )

        renderer.render.assert_called_once_with(notification=notification)

    async def test_enqueues_nothing_when_no_users_found(
        self,
        sut: TaskIqTelegramNotification,
        user_repo: AsyncMock,
        sent: SentTasks,
    ) -> None:
        # pyrefly: ignore[implicit-any-empty-container]
        user_repo.get_by_ids.return_value = []

        await sut.send_many(user_ids=[], notification=DummyNotification())

        assert sent.calls == []

    async def test_limits_concurrent_enqueues(
        self,
        registered_broker: InMemoryBroker,
        renderer: AsyncMock,
        container: AsyncContainer,
        text: Text,
        user_repo: AsyncMock,
        sent: SentTasks,
    ) -> None:
        limit = 2
        users = [UserFactory.build(telegram_id=TelegramId(i)) for i in range(1, 8)]
        user_repo.get_by_ids.return_value = users
        sut = TaskIqTelegramNotification(
            broker=registered_broker,
            renderer=renderer,
            app_container=container,
            text=text,
            concurrency_limit=limit,
        )

        await sut.send_many(
            user_ids=[user.id for user in users],
            notification=DummyNotification(),
        )

        assert len(sent.calls) == len(users)
        assert sent.max_in_flight == limit


class TestTaskIqTelegramNotificationSend:
    async def test_enqueues_rendered_message_for_single_user(
        self,
        sut: TaskIqTelegramNotification,
        user_repo: AsyncMock,
        sent: SentTasks,
    ) -> None:
        user = UserFactory.build(telegram_id=TelegramId(42))
        user_repo.get_by_ids.return_value = [user]

        await sut.send(user_id=user.id, notification=DummyNotification())

        assert sent.calls == [(42, RENDERED.text, MARKUP)]
        user_repo.get_by_ids.assert_awaited_once_with(user_ids=[user.id])
