from html import escape
from typing import override

from kworktracker.app.kwork.cmd.sync import NewProjectNotification
from kworktracker.infra.common.notification.renderer.abc import (
    RenderedMessage,
    Renderer,
)
from kworktracker.presentation.aiogram.kb import ProjectMsgKeyboard
from kworktracker.presentation.aiogram.port import Text
from kworktracker.presentation.aiogram.util.misc import truncate
from kworktracker.presentation.aiogram.util.normalizer import TextNormalizer


class NewProjectRenderer(Renderer[NewProjectNotification]):
    I18N_KEY = "fetched-new-project-notification"
    MAX_DESCRIPTION_LENGTH = 2500

    def __init__(self, text: Text, normalizer: TextNormalizer) -> None:
        self._text = text
        self._normalize = normalizer

    @override
    def __call__(self, notification: NewProjectNotification) -> RenderedMessage:
        snap = notification.project.snapshot

        return RenderedMessage(
            text=self._text(
                self.I18N_KEY,
                name=escape(snap.name, quote=False),
                description=escape(
                    truncate(
                        self._normalize(
                            snap.description,
                        ),
                        limit=self.MAX_DESCRIPTION_LENGTH,
                    )
                ),
                offers=snap.offers,
                desired_budget=snap.desired_budget,
                permissible_budget=snap.permissible_budget,
                hiring_percentage=snap.hiring_percentage,
            ),
            markup=ProjectMsgKeyboard.make(
                text=self._text,
                link=snap.link,
                external_id=notification.project.external_id,
            ),
        )
