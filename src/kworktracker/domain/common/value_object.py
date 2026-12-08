from dataclasses import dataclass

from kworktracker.domain.user.entity import User
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.value_object import UserId


@dataclass(slots=True, frozen=True)
class UserActor:
    id: UserId
    role: UserRole

    @classmethod
    def from_user(cls, user: User) -> UserActor:
        return UserActor(role=user.role, id=user.id)


@dataclass(slots=True, frozen=True)
class SystemActor:
    service_name: str


type Actor = UserActor | SystemActor
