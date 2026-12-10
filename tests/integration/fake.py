from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final, override

from kworktracker.app.common.port.actor_provider import ActorProvider
from kworktracker.domain.common.value_object import Actor, SystemActor
from kworktracker.domain.user.enums import UserRole
from kworktracker.domain.user.port import UserAdminsProvider
from kworktracker.domain.user.value_object import TelegramId
from tests.factory.common import UserActorFactory

DEFAULT_ADMIN_TG_ID: Final[TelegramId] = TelegramId(2)

DEFAULT_ADMINS: Final[frozenset[TelegramId]] = frozenset({DEFAULT_ADMIN_TG_ID})

DEFAULT_SYSTEM_ACTOR: Final[SystemActor] = SystemActor(service_name="test")


@dataclass(slots=True)
class FakeActorProvider(ActorProvider):
    actor: Actor

    @override
    async def get(self) -> Actor:
        return self.actor

    @classmethod
    def make_with_user(cls, user_role: UserRole = UserRole.ADMIN) -> FakeActorProvider:
        return FakeActorProvider(actor=UserActorFactory.build(role=user_role))

    @classmethod
    def make_with_system(cls) -> FakeActorProvider:
        return FakeActorProvider(actor=DEFAULT_SYSTEM_ACTOR)


class FakeUserAdminsProvider(UserAdminsProvider):
    def __init__(self, admins: Iterable[TelegramId] | None = None) -> None:
        self.admins = frozenset(admins) if admins else DEFAULT_ADMINS

    @override
    def get(self) -> frozenset[TelegramId]:
        return self.admins
