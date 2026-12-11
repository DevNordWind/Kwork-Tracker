from collections.abc import Iterable
from typing import override

from aiogram.types import Message
from aiogram.types.callback_query import CallbackQuery

from kworktracker.presentation.aiogram.port import Text


class FakeText(Text):
    def __init__(self, exist_keys: Iterable[str] | None = None) -> None:
        self.keys: set[str] = set(exist_keys) if exist_keys else set()
        self.called_with = {}

    def add_key(self, key: str, event: CallbackQuery | Message) -> None:
        match event:
            case Message():
                self.keys.add(key)
            case CallbackQuery():
                self.keys.add(key + ".call")

    @override
    def __call__(self, key: str, **kwargs: object) -> str:
        if kwargs:
            self.called_with = kwargs

        return key

    @override
    def is_key_exist(self, key: str) -> bool:
        return key in self.keys
