from dishka import Provider, Scope, provide
from dishka.integrations.aiogram import (
    AiogramMiddlewareData,
    AiogramProvider as DishkaAiogramProvider,
)

from kworktracker.app.common.port import ActorProvider
from kworktracker.app.user.cmd.sync import SyncUser, SyncUserCmd
from kworktracker.domain.common.value_object import UserActor
from kworktracker.infra.framework.task_iq.actor_provider import TaskIqActorProvider
from kworktracker.infra.presentation.text import FluentTranslatorHub
from kworktracker.presentation.aiogram.adapter.actor_provider import (
    AiogramActorProvider,
)
from kworktracker.presentation.aiogram.port import Text, TranslatorHub
from kworktracker.presentation.aiogram.util.error_translator import ErrorTranslator


class TextProvider(Provider):
    scope = Scope.APP

    @provide
    async def t_hub(self) -> TranslatorHub:
        return FluentTranslatorHub()

    @provide
    async def text(self, t_hub: TranslatorHub) -> Text:
        return t_hub()


class AiogramAdaptersProvider(DishkaAiogramProvider):
    scope = Scope.REQUEST

    @provide
    async def actor(
        self, handler: SyncUser, middleware_data: AiogramMiddlewareData
    ) -> UserActor:
        return await handler(
            cmd=SyncUserCmd(telegram_id=middleware_data["event_from_user"].id)
        )

    @provide
    async def actor_provider(self, actor: UserActor) -> ActorProvider:
        return AiogramActorProvider(actor=actor)

    @provide(scope=Scope.APP)
    async def error_translator(self, text: Text) -> ErrorTranslator:
        return ErrorTranslator(text=text)


class TaskIqAdaptersProvider(Provider):
    scope = Scope.APP

    @provide
    async def actor_provider(self) -> ActorProvider:
        return TaskIqActorProvider()
