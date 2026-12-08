from dataclasses import dataclass
from typing import override

from kworktracker.app.common.port.actor_provider import ActorProvider
from kworktracker.domain.common.value_object import Actor
from kworktracker.domain.user.enums import UserRole
from tests.factory.common import UserActorFactory


@dataclass(slots=True)
class FakeActorProvider(ActorProvider):
    actor: Actor

    @override
    async def get(self) -> Actor:
        return self.actor

    @classmethod
    def make_with_user(cls, user_role: UserRole = UserRole.ADMIN) -> FakeActorProvider:
        return FakeActorProvider(actor=UserActorFactory.build(role=user_role))
