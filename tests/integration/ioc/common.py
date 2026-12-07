from uuid import uuid7

from dishka import Provider, Scope, provide

from kworktracker.app.common.port import DatabaseSession
from kworktracker.domain.port.clock import Clock
from kworktracker.domain.port.uuid_provider import UUIDProvider
from kworktracker.infra.common.clock import SystemClock
from kworktracker.infra.common.session import SqlADatabaseSession


class TestCommonAdaptersProvider(Provider):
    clock = provide(SystemClock, provides=Clock, scope=Scope.APP)

    @provide(scope=Scope.APP)
    async def uuid_provider(self) -> UUIDProvider:
        return uuid7

    session = provide(
        SqlADatabaseSession, provides=DatabaseSession, scope=Scope.REQUEST
    )
