from abc import ABC, abstractmethod
from collections.abc import Sequence

from kworktracker.domain.user.entity import User
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.value_object import TelegramId, UserId


class UserRepo(ABC):
    @abstractmethod
    async def add(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_role(self, role: UserRole) -> Sequence[User]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_ids(
        self, user_ids: Sequence[UserId], *, is_bot_banned: bool | None = None
    ) -> Sequence[User]:
        raise NotImplementedError

    @abstractmethod
    async def get(self, user_id: UserId) -> User | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_telegram_id(self, telegram_id: TelegramId) -> User | None:
        raise NotImplementedError
