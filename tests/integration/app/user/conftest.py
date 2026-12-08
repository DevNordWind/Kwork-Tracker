import pytest_asyncio
from dishka import AsyncContainer

from kworktracker.app.user.cmd.sync import SyncUser


@pytest_asyncio.fixture
async def register_user(scope_container: AsyncContainer) -> SyncUser:
    return await scope_container.get(SyncUser)
