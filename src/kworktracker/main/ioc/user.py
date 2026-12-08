from dishka import Provider, Scope, provide, provide_all

from kworktracker.app.user.cmd.register import RegisterUser
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.factory import UserFactory
from kworktracker.domain.user.port import UserAdminsProvider
from kworktracker.infra.user.admin_provider import ConfigAdminsProvider
from kworktracker.infra.user.repo import SqlAUserRepo


class UserDomainProvider(Provider):
    scope = Scope.APP

    factory = provide(UserFactory)


class UserHandlersProvider(Provider):
    scope = Scope.REQUEST

    handlers = provide_all(RegisterUser)


class UserAdaptersProvider(Provider):
    scope = Scope.REQUEST

    repo = provide(SqlAUserRepo, provides=UserRepo)
    admins_provider = provide(
        ConfigAdminsProvider, provides=UserAdminsProvider, scope=Scope.APP
    )
