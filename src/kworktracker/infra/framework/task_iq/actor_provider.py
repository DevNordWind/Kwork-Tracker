from typing import Final, override

from kworktracker.app.common.port import ActorProvider
from kworktracker.domain.common.value_object import SystemActor

_ACTOR: Final[SystemActor] = SystemActor(service_name="TaskIq")


class TaskIqActorProvider(ActorProvider):
    @override
    async def get(self) -> SystemActor:
        return _ACTOR
