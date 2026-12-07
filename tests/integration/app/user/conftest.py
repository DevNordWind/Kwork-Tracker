import pytest_asyncio
from dishka import AsyncContainer

from kworktracker.app.user.cmd.register import RegisterUser


@pytest_asyncio.fixture
async def register_user(scope_container: AsyncContainer) -> RegisterUser:
    return await scope_container.get(RegisterUser)
