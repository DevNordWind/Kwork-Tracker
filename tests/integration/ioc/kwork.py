from dishka import Provider, Scope, provide

from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.infra.kwork.repo import SqlAKworkProjectRepo


class TestKworkProjectAdaptersProvider(Provider):
    scope = Scope.REQUEST

    repo = provide(SqlAKworkProjectRepo, provides=KworkProjectRepo)
