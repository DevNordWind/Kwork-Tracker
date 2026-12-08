from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from kworktracker.app.kwork.dto import KworkProjectDTO
from kworktracker.infra.common.notification.renderer.project.renderer import RefreshCb
from kworktracker.presentation.port.text import Text


class ProjectMsgKeyboard:
    I18N_KEY = "fetched-new-project-notification"
    BUTTON_I18N_KEY = "fetched-new-project-notification.btn"
    REFRESH_BUTTON_I18N_KEY = "fetched-new-project-notification.refresh-btn"

    @classmethod
    def make(cls, text: Text, project: KworkProjectDTO) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=text(cls.BUTTON_I18N_KEY), url=project["snapshot"]["link"]
                    ),
                ],
                [
                    InlineKeyboardButton(
                        text=text(
                            cls.REFRESH_BUTTON_I18N_KEY,
                        ),
                        callback_data=RefreshCb(
                            external_id=project["external_id"]
                        ).pack(),
                    )
                ],
            ]
        )
