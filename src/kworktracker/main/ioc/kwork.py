from dishka import Provider, Scope, provide, provide_all
from dishka.dependency_source.composite import CompositeDependencySource
from kwork import Kwork

from kworktracker.app.kwork.cmd.refresh import RefreshKworkProject
from kworktracker.app.kwork.port.data_provider import KworkProjectDataProvider
from kworktracker.app.kwork.port.reader import KworkProjectReader
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.kwork.query.read import ReadKworkProject
from kworktracker.config.kwork import KworkConfig
from kworktracker.domain.factory.kwork import KworkProjectFactory
from kworktracker.infra.kwork.provider.provider import (
    AioHTTPKworkProjectDataProvider,
    ProviderConfig,
)
from kworktracker.infra.kwork.reader import SqlAKworkProjectReader
from kworktracker.infra.kwork.repo import SqlAKworkProjectRepo


class KworkProjectDomainProvider(Provider):
    scope = Scope.APP

    factory = provide(KworkProjectFactory)


class KworkProjectHandlersProvider(Provider):
    scope = Scope.REQUEST

    handlers = provide_all(RefreshKworkProject)
    queries = provide_all(ReadKworkProject)


class KworkProjectAdaptersProvider(Provider):
    scope = Scope.REQUEST

    repo = provide(SqlAKworkProjectRepo, provides=KworkProjectRepo)
    reader: CompositeDependencySource = provide(
        SqlAKworkProjectReader, provides=KworkProjectReader
    )

    @provide(scope=Scope.APP)
    async def project_data_provider(
        self, config: KworkConfig, kwork: Kwork
    ) -> KworkProjectDataProvider:
        return AioHTTPKworkProjectDataProvider(
            kwork=kwork,
            config=ProviderConfig(
                category_ids=list(config.category_ids),
            ),
        )
