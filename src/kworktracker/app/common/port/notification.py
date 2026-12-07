from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass

from kworktracker.domain.value_object.user import UserId


@dataclass(slots=True, frozen=True)
class Notification:
    """Base class for all notifications."""


class NotificationService(ABC):
    @abstractmethod
    async def send(
        self,
        user_id: UserId,
        notification: Notification,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def send_many(
        self,
        user_ids: Sequence[UserId],
        notification: Notification,
    ) -> None:
        raise NotImplementedError
