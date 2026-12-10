from abc import ABC, abstractmethod
from dataclasses import dataclass

from aiogram.types import InlineKeyboardMarkup

from kworktracker.app.common.port.notification import Notification


class NoRendererError(LookupError): ...


@dataclass(slots=True, frozen=True)
class RenderedMessage:
    text: str
    markup: InlineKeyboardMarkup | None = None


class Renderer[NotificationT: Notification](ABC):
    @abstractmethod
    def __call__(self, notification: NotificationT) -> RenderedMessage:
        raise NotImplementedError
