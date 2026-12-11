import logging
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any

import pytest
import pytest_asyncio
from aiogram import Router
from aiogram.methods import AnswerCallbackQuery, SendMessage
from aiogram.types import (
    CallbackQuery,
    Chat,
    ErrorEvent,
    Message,
    Update,
    User,
)
from dishka import AsyncContainer, Provider, Scope, make_async_container

from kworktracker.app.common.exception import AppError
from kworktracker.domain.common.exception import DomainError
from kworktracker.presentation.aiogram.router.error import make_error_router
from kworktracker.presentation.aiogram.util.error_translator import ErrorTranslator
from tests.unit.presentation.aiogram.mocked_bot import MockedBot

pytestmark = pytest.mark.asyncio

ERROR_LOG_MESSAGE = "Exception while processing update"
CHAT_ID = 100500
CALLBACK_ID = "callback-id"


class AppErrorStubError(AppError): ...


class DomainErrorStubError(DomainError): ...


class AppAndDomainErrorStubError(AppError, DomainError): ...


class ErrorTranslatorStub:
    def translate_error(self, event: Message | CallbackQuery, err: Exception) -> str:
        return f"{type(event).__name__}|{type(err).__name__}"


def make_user() -> User:
    return User(id=1, is_bot=False, first_name="Test")


def make_message(bot: MockedBot, *, message_id: int = 1) -> Message:
    return Message(
        message_id=message_id,
        date=datetime.now(tz=UTC),
        chat=Chat(id=CHAT_ID, type="private"),
        from_user=make_user(),
        text="hello",
    ).as_(bot)


def make_callback_query(bot: MockedBot) -> CallbackQuery:
    return CallbackQuery(
        id=CALLBACK_ID,
        from_user=make_user(),
        chat_instance="chat-instance",
        data="data",
    ).as_(bot)


def make_error_event(update: Update, exception: Exception) -> ErrorEvent:
    return ErrorEvent(update=update, exception=exception)


@pytest.fixture
def bot() -> MockedBot:
    return MockedBot()


@pytest_asyncio.fixture
async def container() -> AsyncIterator[AsyncContainer]:
    provider = Provider(scope=Scope.APP)
    provider.provide(ErrorTranslatorStub, provides=ErrorTranslator)
    container = make_async_container(provider)
    yield container
    await container.close()


@pytest.fixture
def router() -> Router:
    return make_error_router()


async def handle(
    router: Router,
    container: AsyncContainer,
    event: ErrorEvent,
) -> Any:  # noqa: ANN401
    return await router.propagate_event(
        update_type="error",
        event=event,
        dishka_container=container,
    )


def error_log_records(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    return [r for r in caplog.records if r.getMessage() == ERROR_LOG_MESSAGE]


class TestOnError:
    async def test_replies_with_translated_text_when_update_has_message(
        self,
        bot: MockedBot,
        router: Router,
        container: AsyncContainer,
    ) -> None:
        # Arrange
        sent_message = make_message(bot, message_id=2)
        bot.add_result_for(SendMessage, ok=True, result=sent_message)
        update = Update(update_id=1, message=make_message(bot))
        event = make_error_event(update, ValueError())

        # Act
        result = await handle(router, container, event)

        # Assert
        request = bot.get_request()
        assert isinstance(request, SendMessage)
        assert request.chat_id == CHAT_ID
        assert request.text == "Message|ValueError"
        assert isinstance(result, Message)
        assert result.message_id == sent_message.message_id

    async def test_answers_with_alert_when_update_has_callback_query(
        self,
        bot: MockedBot,
        router: Router,
        container: AsyncContainer,
    ) -> None:
        # Arrange
        bot.add_result_for(AnswerCallbackQuery, ok=True, result=True)
        update = Update(update_id=1, callback_query=make_callback_query(bot))
        event = make_error_event(update, ValueError())

        # Act
        result = await handle(router, container, event)

        # Assert
        request = bot.get_request()
        assert isinstance(request, AnswerCallbackQuery)
        assert request.callback_query_id == CALLBACK_ID
        assert request.text == "CallbackQuery|ValueError"
        assert request.show_alert is True
        assert result is True

    async def test_does_not_respond_when_update_has_no_message_and_no_callback_query(
        self,
        bot: MockedBot,
        router: Router,
        container: AsyncContainer,
    ) -> None:
        # Arrange
        update = Update(update_id=1)
        event = make_error_event(update, ValueError())

        # Act
        result = await handle(router, container, event)

        # Assert
        assert result is None
        assert bot.sent_requests_count == 0

    @pytest.mark.parametrize(
        "exception",
        [
            pytest.param(RuntimeError(), id="unexpected_error"),
            pytest.param(AppErrorStubError(), id="app_error"),
            pytest.param(
                AppAndDomainErrorStubError(), id="app_error_that_is_also_domain_error"
            ),
        ],
    )
    async def test_logs_error_with_traceback_when_exception_is_not_pure_domain_error(
        self,
        exception: Exception,
        router: Router,
        container: AsyncContainer,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        # Arrange
        event = make_error_event(Update(update_id=1), exception)

        # Act
        with caplog.at_level(logging.ERROR):
            await handle(router, container, event)

        # Assert
        records = error_log_records(caplog)
        assert len(records) == 1
        assert records[0].levelno == logging.ERROR
        assert records[0].exc_info is not None
        # pyrefly: ignore[unsupported-operation]
        assert records[0].exc_info[1] is exception

    async def test_does_not_log_when_exception_is_pure_domain_error(
        self,
        router: Router,
        container: AsyncContainer,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        # Arrange
        event = make_error_event(Update(update_id=1), DomainErrorStubError())

        # Act
        with caplog.at_level(logging.DEBUG):
            await handle(router, container, event)

        # Assert
        assert error_log_records(caplog) == []

    async def test_still_responds_to_user_when_domain_error_is_not_logged(
        self,
        bot: MockedBot,
        router: Router,
        container: AsyncContainer,
    ) -> None:
        # Arrange
        bot.add_result_for(SendMessage, ok=True, result=make_message(bot, message_id=2))
        update = Update(update_id=1, message=make_message(bot))
        event = make_error_event(update, DomainErrorStubError())

        # Act
        await handle(router, container, event)

        # Assert
        request = bot.get_request()
        assert isinstance(request, SendMessage)
        assert request.text == "Message|DomainErrorStubError"
