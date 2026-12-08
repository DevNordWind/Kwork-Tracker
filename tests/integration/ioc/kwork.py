from dishka import Provider, Scope, provide, provide_all

from kworktracker.app.kwork.port.reader import KworkProjectReader
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.kwork.query.read import ReadKworkProject
from kworktracker.infra.kwork.reader import SqlAKworkProjectReader
from kworktracker.infra.kwork.repo import SqlAKworkProjectRepo


class TestKworkProjectHandlersProvider(Provider):
    scope = Scope.REQUEST

    queries = provide_all(ReadKworkProject)


class TestKworkProjectAdaptersProvider(Provider):
    scope = Scope.REQUEST

    repo = provide(SqlAKworkProjectRepo, provides=KworkProjectRepo)
    reader = provide(SqlAKworkProjectReader, provides=KworkProjectReader)
