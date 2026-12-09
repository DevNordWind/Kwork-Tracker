from html import escape

from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery,
    InaccessibleMessage,
    Message,
)
from dishka import FromDishka
from dishka.integrations.aiogram import inject

from kworktracker.app.kwork.cmd.refresh import (
    RefreshKworkProject,
    RefreshKworkProjectCmd,
)
from kworktracker.app.kwork.dto import KworkProjectDTO
from kworktracker.app.kwork.query.read import ReadKworkProject, ReadKworkProjectQuery
from kworktracker.infra.common.notification.normalizer import TextNormalizer
from kworktracker.infra.common.notification.renderer.project.renderer import RefreshCb
from kworktracker.presentation.aiogram.kb import ProjectMsgKeyboard
from kworktracker.presentation.port.text import Text


def make_project_router() -> Router:
    router = Router()

    @router.callback_query(RefreshCb.filter())
    @inject
    async def on_refresh(
        callback: CallbackQuery,
        callback_data: RefreshCb,
        t: FromDishka[Text],
        read_handler: FromDishka[ReadKworkProject],
        refresh_handler: FromDishka[RefreshKworkProject],
        normalize: FromDishka[TextNormalizer],
    ) -> Message | bool | None:
        await refresh_handler(
            RefreshKworkProjectCmd(external_id=callback_data.external_id)
        )

        refreshed = await read_handler(
            ReadKworkProjectQuery(external_id=callback_data.external_id)
        )

        text: str = _render_refreshed_project(
            t=t, normalize=normalize, refreshed=refreshed
        )

        match callback.message:
            case Message():
                try:
                    return await callback.message.edit_text(
                        text=text, reply_markup=callback.message.reply_markup
                    )
                except TelegramBadRequest as e:
                    if "message is not modified" in e.message:
                        return None

                    raise

            case InaccessibleMessage():
                return await callback.message.answer(
                    text=text,
                    reply_markup=ProjectMsgKeyboard.make(text=t, project=refreshed),
                )

    return router


def _render_refreshed_project(
    t: Text, normalize: TextNormalizer, refreshed: KworkProjectDTO
) -> str:
    text: str = t(
        "refreshed-project",
        name=escape(refreshed["snapshot"]["name"], quote=False),
        description=_truncate(
            normalize(refreshed["snapshot"]["description"]),
            2500,
        ),
        offers=refreshed["snapshot"]["offers"],
        desired_budget=refreshed["snapshot"]["desired_budget"],
        permissible_budget=refreshed["snapshot"]["permissible_budget"],
        hiring_percentage=refreshed["snapshot"]["hiring_percentage"],
    )

    if refreshed["refreshed_at"] is not None:
        text += "\n\n" + t(
            "refreshed-project-refreshed-at", refreshed_at=refreshed["refreshed_at"]
        )

    return text


def _truncate(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit].rstrip() + "…"
