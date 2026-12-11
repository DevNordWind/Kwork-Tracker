from typing import Any

import pytest
from aiogram.types import CallbackQuery, Chat, Message, User

from kworktracker.app.common.exception import AppError, ConcurrencyError
from kworktracker.domain.common.exception import DomainError, EntityNotFoundError
from kworktracker.domain.kwork.exception import KworkProjectNotFoundError
from kworktracker.domain.kwork.value_object import KworkProjectExternalId
from kworktracker.presentation.aiogram.util.error_translator import ErrorTranslator
from tests.const import FIXED_DATETIME
from tests.unit.presentation.aiogram.util.fake import FakeText

_MSG = Message(
    message_id=123,
    date=FIXED_DATETIME,
    chat=Chat(id=123, type="private"),
    from_user=User(id=1, is_bot=False, first_name="Test"),
    text="hello",
)
_CALLBACK = CallbackQuery(
    id="cb-1",
    from_user=User(id=1, is_bot=False, first_name="Test"),
    chat_instance="chat-instance",
    data="payload",
    message=_MSG,
)


class TestErrorTranslator:
    @pytest.mark.parametrize("event", [_CALLBACK, _MSG])
    def test_returns_fallback_on_not_application_error(
        self, text: FakeText, event: CallbackQuery | Message
    ) -> None:
        # Arrange
        translator = ErrorTranslator(text)

        # Act
        translated = translator.translate_error(event, Exception())

        # Assert
        self._assert(event, translated, expected=ErrorTranslator.FALLBACK_KEY)

    @pytest.mark.parametrize("event", [_CALLBACK, _MSG])
    def test_returns_fallback_untranslated_app_err(
        self, text: FakeText, event: CallbackQuery | Message
    ) -> None:
        # Arrange
        translator = ErrorTranslator(text)

        # Act
        translated = translator.translate_error(event, DomainError())

        # Assert
        self._assert(event, translated, expected=ErrorTranslator.FALLBACK_KEY)

    @pytest.mark.parametrize(
        ("err", "called_with"),
        [
            (DomainError(), {}),
            (
                EntityNotFoundError(ident="123", entity_kind="test_entity"),
                {"entity_kind": "test_entity"},
            ),
            (ConcurrencyError(), {}),
        ],
    )
    @pytest.mark.parametrize("event", [_CALLBACK, _MSG])
    def test_returns_msg_by_err_name_on_registered_application_error(
        self,
        text: FakeText,
        event: CallbackQuery | Message,
        err: DomainError | AppError,
        called_with: dict[str, Any],
    ) -> None:
        # Arrange
        expected = err.__class__.__name__
        text.add_key(expected, event)
        translator = ErrorTranslator(text)

        # Act
        translated = translator.translate_error(event, err)

        # Assert
        self._assert(event, translated, expected=expected)
        assert text.called_with == called_with

    @pytest.mark.parametrize("event", [_CALLBACK, _MSG])
    def test_find_key_by_mro(
        self, text: FakeText, event: CallbackQuery | Message
    ) -> None:
        # Arrange
        untranslated_err = KworkProjectNotFoundError(ident=KworkProjectExternalId(123))
        translated_err = EntityNotFoundError(
            ident=untranslated_err.ident, entity_kind=untranslated_err.entity_kind
        )
        expected_key = translated_err.__class__.__name__
        expected_called_with = {"entity_kind": untranslated_err.entity_kind}
        text.add_key(key=expected_key, event=event)
        translator = ErrorTranslator(text)

        # Assert
        translated = translator.translate_error(err=untranslated_err, event=event)

        # Act
        self._assert(event, translated, expected_key)
        assert text.called_with == expected_called_with

    def _assert(
        self, event: CallbackQuery | Message, translated: str, expected: str
    ) -> None:
        if isinstance(event, Message):
            assert translated == expected
            return

        assert translated == expected + ".call"
