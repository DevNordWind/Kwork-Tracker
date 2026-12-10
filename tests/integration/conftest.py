from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from dishka import AsyncContainer, make_async_container
from sqlalchemy.ext.asyncio import AsyncEngine
from testcontainers.community.postgres import PostgresContainer

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.infra.framework.sql_a.table import map_all
from kworktracker.main.ioc import (
    ConfigProvider,
    KworkProjectDomainProvider,
    UserDomainProvider,
)
from tests.integration.ioc import (
    TestCommonAdaptersProvider,
    TestKworkProjectAdaptersProvider,
    TestSqlAlchemyProvider,
    TestUserAdaptersProvider,
    TestUserDomainProvider,
    TestUserHandlersProvider,
)
from tests.integration.ioc.kwork import TestKworkProjectHandlersProvider


@pytest.fixture(scope="session")
def postgres_container() -> Iterator[PostgresContainer]:
    with PostgresContainer("postgres:18.6-alpine3.24") as container:
        yield container


@pytest.fixture(scope="session")
def db_connection_url(postgres_container: PostgresContainer) -> str:
    connection_url: str = postgres_container.get_connection_url()

    return connection_url.replace(
        "postgresql+psycopg2://",
        "postgresql+psycopg://",
    )


@pytest.fixture(scope="session")
def alembic_config(db_connection_url: str) -> Config:
    current = Path(__file__).resolve()

    project_root = next(
        parent for parent in current.parents if (parent / "alembic.ini").exists()
    )

    config = Config(str(project_root / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", db_connection_url)

    return config


@pytest.fixture(scope="session")
def apply_migrations(alembic_config: Config) -> Iterator[None]:
    command.upgrade(alembic_config, "head")
    yield
    command.downgrade(alembic_config, "base")


@pytest_asyncio.fixture(scope="session")
async def container(
    db_connection_url: str,
    apply_migrations: None,  # noqa: ARG001
) -> AsyncIterator[AsyncContainer]:
    map_all()

    container = make_async_container(
        TestKworkProjectAdaptersProvider(),
        KworkProjectDomainProvider(),
        TestCommonAdaptersProvider(),
        TestKworkProjectHandlersProvider(),
        ConfigProvider(),
        TestUserAdaptersProvider(),
        UserDomainProvider(),
        TestUserHandlersProvider(),
        TestUserDomainProvider(),
        TestSqlAlchemyProvider(db_connection_url),
        skip_validation=False,
    )
    yield container
    await container.close()


@pytest_asyncio.fixture(scope="function")
async def scope_container(container: AsyncContainer) -> AsyncIterator[AsyncContainer]:
    async with container() as scope:
        yield scope


@pytest_asyncio.fixture(scope="function")
async def session(scope_container: AsyncContainer) -> DatabaseSession:
    return await scope_container.get(DatabaseSession)


@pytest_asyncio.fixture(scope="function")
async def engine(container: AsyncContainer) -> AsyncEngine:
    return await container.get(AsyncEngine)


@pytest_asyncio.fixture(scope="function")
async def user_repo(scope_container: AsyncContainer) -> UserRepo:
    return await scope_container.get(UserRepo)


@pytest_asyncio.fixture(scope="function")
async def project_repo(scope_container: AsyncContainer) -> KworkProjectRepo:
    return await scope_container.get(KworkProjectRepo)
