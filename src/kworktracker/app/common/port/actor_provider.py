from abc import ABC, abstractmethod

from kworktracker.domain.common.value_object import Actor


class ActorProvider(ABC):
    @abstractmethod
    async def get(self) -> Actor:
        raise NotImplementedError
