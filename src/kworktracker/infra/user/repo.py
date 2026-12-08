from collections.abc import Sequence
from typing import override

from sqlalchemy import any_, bindparam, select
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.asyncio import AsyncSession

from kworktracker.app.user.port.repo import UserRepo
from kworktracker.domain.user.entity import User
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.value_object import TelegramId, UserId
from kworktracker.infra.framework.sql_a.table.user import user_table

_GET_BY_ROLE = select(User).where(user_table.c.role == bindparam("role"))

_GET_BY_IDS = select(User).where(
    user_table.c.id == any_(bindparam("ids", type_=ARRAY(user_table.c.id.type)))
)

_GET_BY_TELEGRAM_ID = select(User).where(
    user_table.c.telegram_id == bindparam("telegram_id")
)


class SqlAUserRepo(UserRepo):
    __slots__ = ("_session",)

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, user: User) -> None:
        self._session.add(user)

    @override
    async def get_by_role(self, role: UserRole) -> Sequence[User]:
        result = await self._session.scalars(_GET_BY_ROLE, {"role": role})
        return result.all()

    @override
    async def get_by_ids(self, user_ids: Sequence[UserId]) -> Sequence[User]:
        if not user_ids:
            return []

        result = await self._session.scalars(_GET_BY_IDS, {"ids": list(set(user_ids))})
        return result.all()

    @override
    async def get(self, user_id: UserId) -> User | None:
        return await self._session.get(User, user_id)

    @override
    async def get_by_telegram_id(self, telegram_id: TelegramId) -> User | None:
        return await self._session.scalar(
            _GET_BY_TELEGRAM_ID, {"telegram_id": telegram_id}
        )
