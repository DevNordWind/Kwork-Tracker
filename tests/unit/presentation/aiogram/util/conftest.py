import pytest
from aiogram.types import CallbackQuery, Chat, Message, User

from tests.const import FIXED_DATETIME
from tests.unit.presentation.aiogram.util.fake import FakeText


@pytest.fixture
def text() -> FakeText:
    return FakeText()


@pytest.fixture
def message() -> Message:
    return Message(
        message_id=123,
        date=FIXED_DATETIME,
        chat=Chat(id=123, type="private"),
        from_user=User(id=1, is_bot=False, first_name="Test"),
        text="hello",
    )


@pytest.fixture
def callback(message: Message) -> CallbackQuery:
    return CallbackQuery(
        id="cb-1",
        from_user=User(id=1, is_bot=False, first_name="Test"),
        chat_instance="chat-instance",
        data="payload",
        message=message,
    )
