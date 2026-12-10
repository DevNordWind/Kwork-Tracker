import logging
from typing import Any

from aiogram.types import CallbackQuery, Message

from kworktracker.app.common.exception import AppError
from kworktracker.domain.common.exception import (
    DomainConflictError,
    DomainError,
    DomainPermissionDeniedError,
    EntityNotFoundError,
)
from kworktracker.presentation.aiogram.port import Text

logger = logging.getLogger(__name__)


def extract_domain(err: DomainError) -> dict[str, Any]:
    match err:
        case (
            EntityNotFoundError()
            | DomainConflictError()
            | DomainPermissionDeniedError()
        ):
            return {"entity_kind": err.entity_kind}

    return {}


class ErrorTranslator:
    FALLBACK_KEY = "fallback-error"

    def __init__(self, text: Text) -> None:
        self._text = text

    def translate_error(self, event: CallbackQuery | Message, err: Exception) -> str:
        if not isinstance(err, (DomainError, AppError)):
            return self._text(
                key=self._build_key(self.FALLBACK_KEY, event=event),
            )

        key: str = self._build_key(err.__class__.__name__, event=event)

        if not self._text.is_key_exist(key=key):
            for tp in type(err).__mro__:
                if not issubclass(tp, (DomainError, AppError)):
                    continue

                new_key = self._build_key(tp.__name__, event=event)
                if self._text.is_key_exist(key=new_key):
                    return self._text(key=new_key, **self._extract_ctx(err))

            logger.warning("Error translation missing: %s", key)

            return self._text(
                key=self._build_key(self.FALLBACK_KEY, event=event),
            )

        return self._text(
            key=key,
            **self._extract_ctx(err),
        )

    def _extract_ctx(self, err: DomainError | AppError) -> dict[str, Any]:
        if isinstance(err, DomainError):
            return extract_domain(err)

        return {}

    def _build_key(self, key: str, event: CallbackQuery | Message) -> str:
        if isinstance(event, CallbackQuery):
            return f"{key}.call"

        return key
