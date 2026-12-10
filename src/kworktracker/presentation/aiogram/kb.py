from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from kworktracker.presentation.aiogram.port import Text


class RefreshCb(CallbackData, prefix="R_P"):
    external_id: int


class ProjectMsgKeyboard:
    BUTTON_I18N_KEY = "fetched-new-project-notification.btn"
    REFRESH_BUTTON_I18N_KEY = "fetched-new-project-notification.refresh-btn"

    @classmethod
    def make(cls, text: Text, link: str, external_id: int) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text=text(cls.BUTTON_I18N_KEY), url=link),
                ],
                [
                    InlineKeyboardButton(
                        text=text(
                            cls.REFRESH_BUTTON_I18N_KEY,
                        ),
                        callback_data=RefreshCb(external_id=external_id).pack(),
                    )
                ],
            ]
        )
