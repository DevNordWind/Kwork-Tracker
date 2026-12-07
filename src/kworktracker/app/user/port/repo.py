from abc import ABC, abstractmethod
from collections.abc import Sequence

from kworktracker.domain.entity.user import User
from kworktracker.domain.enums.user import UserRole
from kworktracker.domain.value_object.user import UserId


class UserRepo(ABC):
    @abstractmethod
    async def add(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_role(self, role: UserRole) -> Sequence[User]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_ids(self, user_ids: Sequence[UserId]) -> Sequence[User]:
        raise NotImplementedError

    @abstractmethod
    async def get(self, user_id: UserId) -> User | None:
        raise NotImplementedError
