from typing import override

from kworktracker.app.common.port import ActorProvider
from kworktracker.domain.common.value_object import UserActor


class AiogramActorProvider(ActorProvider):
    __slots__ = ("_actor",)

    def __init__(self, actor: UserActor) -> None:
        self._actor = actor

    @override
    async def get(self) -> UserActor:
        return self._actor
