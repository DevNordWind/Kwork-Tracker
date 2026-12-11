from dishka import Provider, Scope, provide, provide_all

from kworktracker.app.user.cmd.sync import SyncUser
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.port import UserAdminsProvider
from kworktracker.domain.user.service import UserService
from kworktracker.infra.user.repo import SqlAUserRepo
from tests.integration.fake import FakeUserAdminsProvider


class TestUserDomainProvider(Provider):
    scope = Scope.REQUEST

    factory = provide(UserService)


class TestUserHandlersProvider(Provider):
    scope = Scope.REQUEST
    handlers = provide_all(SyncUser)


class TestUserAdaptersProvider(Provider):
    scope = Scope.REQUEST

    repo = provide(SqlAUserRepo, provides=UserRepo)

    @provide
    async def admins_provider(self) -> UserAdminsProvider:
        return FakeUserAdminsProvider()
