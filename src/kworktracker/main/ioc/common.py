from uuid import uuid7

from dishka import AsyncContainer, Provider, Scope, provide
from taskiq import AsyncBroker

from kworktracker.app.common.port import DatabaseSession, NotificationService
from kworktracker.domain.port.clock import Clock
from kworktracker.domain.port.uuid_provider import UUIDProvider
from kworktracker.infra.common.clock import SystemClock
from kworktracker.infra.common.notification import TaskIqTelegramNotification
from kworktracker.infra.common.notification.normalizer import TextNormalizer
from kworktracker.infra.common.notification.renderer.registry import RendererRegistry
from kworktracker.infra.common.notification.setup import setup_registry
from kworktracker.infra.common.session import SqlADatabaseSession
from kworktracker.presentation.aiogram.port.text import Text


class CommonAdaptersProvider(Provider):
    clock = provide(SystemClock, provides=Clock, scope=Scope.APP)

    @provide(scope=Scope.APP)
    async def uuid_provider(self) -> UUIDProvider:
        return uuid7

    session = provide(
        SqlADatabaseSession, provides=DatabaseSession, scope=Scope.REQUEST
    )

    @provide(scope=Scope.APP)
    async def normalizer(self) -> TextNormalizer:
        return TextNormalizer()

    @provide(scope=Scope.APP)
    async def renderer_registry(
        self, text: Text, normalizer: TextNormalizer
    ) -> RendererRegistry:
        return setup_registry(text=text, normalizer=normalizer)

    @provide(scope=Scope.APP)
    async def telegram_notification(
        self,
        broker: AsyncBroker,
        renderer: RendererRegistry,
        app_container: AsyncContainer,
        text: Text,
    ) -> NotificationService:
        return TaskIqTelegramNotification(
            broker=broker, renderer=renderer, app_container=app_container, text=text
        )
