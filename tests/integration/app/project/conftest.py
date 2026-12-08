import pytest_asyncio
from dishka import AsyncContainer

from kworktracker.app.common.port.session import DatabaseSession
from kworktracker.app.kwork.port.repo import KworkProjectRepo
from kworktracker.app.kwork.query.read import ReadKworkProject
from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.factory.kwork import KworkProjectFactory
from tests.integration.app.project.factory import RerfreshKworkProjectFactory


@pytest_asyncio.fixture
async def refresh_factory(
    scope_container: AsyncContainer,
) -> RerfreshKworkProjectFactory:
    return RerfreshKworkProjectFactory(
        project_repo=await scope_container.get(KworkProjectRepo),
        user_repo=await scope_container.get(UserRepo),
        session=await scope_container.get(DatabaseSession),
        project_factory=await scope_container.get(KworkProjectFactory),
    )


@pytest_asyncio.fixture
async def read_kwork(
    scope_container: AsyncContainer,
) -> ReadKworkProject:
    return await scope_container.get(ReadKworkProject)
