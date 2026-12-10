from collections.abc import Sequence
from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.entity import User
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.value_object import TelegramId, UserId
from kworktracker.infra.framework.sql_a.table.user import user_table


class SqlAUserRepo(UserRepo):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, user: User) -> None:
        self._session.add(user)

    @override
    async def get_by_role(self, role: UserRole) -> Sequence[User]:
        stmt = select(User).where(user_table.c.role == role)

        return (await self._session.scalars(stmt)).all()

    @override
    async def get_by_ids(
        self, user_ids: Sequence[UserId], *, is_bot_banned: bool | None = None
    ) -> Sequence[User]:
        stmt = select(User).where(user_table.c.id.in_(user_ids))
        if is_bot_banned is not None:
            stmt = stmt.where(user_table.c.is_bot_banned.is_(is_bot_banned))

        return (await self._session.scalars(stmt)).all()

    @override
    async def get(self, user_id: UserId) -> User | None:
        stmt = select(User).where(user_table.c.id == user_id)

        return await self._session.scalar(stmt)

    @override
    async def get_by_telegram_id(self, telegram_id: TelegramId) -> User | None:
        stmt = select(User).where(user_table.c.telegram_id == telegram_id)

        return await self._session.scalar(stmt)
