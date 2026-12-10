from html import escape
from typing import override

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from kworktracker.app.kwork.cmd.sync import NewProjectNotification
from kworktracker.infra.common.notification.normalizer import TextNormalizer
from kworktracker.infra.common.notification.renderer.abc import (
    RenderedMessage,
    Renderer,
)
from kworktracker.presentation.port.text import Text


class RefreshCb(CallbackData, prefix="R_P"):
    external_id: int


class NewProjectRenderer(Renderer[NewProjectNotification]):
    I18N_KEY = "fetched-new-project-notification"
    BUTTON_I18N_KEY = "fetched-new-project-notification.btn"
    REFRESH_BUTTON_I18N_KEY = "fetched-new-project-notification.refresh-btn"
    MAX_DESCRIPTION_LENGTH = 2500

    def __init__(self, text: Text, normalizer: TextNormalizer) -> None:
        super().__init__(text)
        self._normalize = normalizer

    @override
    def __call__(self, notification: NewProjectNotification) -> RenderedMessage:
        p = notification.project.snapshot

        return RenderedMessage(
            text=self._text(
                self.I18N_KEY,
                name=escape(p.name, quote=False),
                description=_truncate(
                    self._normalize(escape(p.description, quote=False)),
                    self.MAX_DESCRIPTION_LENGTH,
                ),
                offers=p.offers,
                desired_budget=p.desired_budget,
                permissible_budget=p.permissible_budget,
                hiring_percentage=p.hiring_percentage,
            ),
            markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text=self._text(self.BUTTON_I18N_KEY), url=p.link
                        ),
                    ],
                    [
                        InlineKeyboardButton(
                            text=self._text(
                                self.REFRESH_BUTTON_I18N_KEY,
                            ),
                            callback_data=RefreshCb(
                                external_id=notification.project.external_id
                            ).pack(),
                        ),
                    ],
                ]
            ),
        )


def _truncate(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit].rstrip() + "…"
