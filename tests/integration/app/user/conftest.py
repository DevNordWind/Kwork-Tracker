import pytest_asyncio
from dishka import AsyncContainer

from kworktracker.app.common.port import DatabaseSession
from kworktracker.app.user.cmd.sync import SyncUser
from kworktracker.app.user.port.repo import UserRepo

from .factory import MarkBotBannedFactory


@pytest_asyncio.fixture
async def register_user(scope_container: AsyncContainer) -> SyncUser:
    return await scope_container.get(SyncUser)


@pytest_asyncio.fixture
async def mark_bot_banned(scope_container: AsyncContainer) -> MarkBotBannedFactory:
    return MarkBotBannedFactory(
        user_repo=await scope_container.get(UserRepo),
        session=await scope_container.get(DatabaseSession),
    )
