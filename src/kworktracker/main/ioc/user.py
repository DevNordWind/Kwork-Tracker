from dishka import Provider, Scope, provide, provide_all
from dishka.dependency_source.composite import CompositeDependencySource

from kworktracker.app.kwork.cmd.mark_bot_banned import MarkBotBanned
from kworktracker.app.user.cmd.sync import SyncUser
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.port import UserAdminsProvider
from kworktracker.domain.user.service import UserService
from kworktracker.infra.user.admin_provider import ConfigAdminsProvider
from kworktracker.infra.user.repo import SqlAUserRepo


class UserDomainProvider(Provider):
    scope = Scope.APP

    factory: CompositeDependencySource = provide(UserService)


class UserHandlersProvider(Provider):
    scope = Scope.REQUEST

    handlers = provide_all(SyncUser, MarkBotBanned)


class UserAdaptersProvider(Provider):
    scope = Scope.REQUEST

    repo = provide(SqlAUserRepo, provides=UserRepo)
    admins_provider = provide(
        ConfigAdminsProvider, provides=UserAdminsProvider, scope=Scope.APP
    )
