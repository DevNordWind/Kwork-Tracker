from abc import ABC, abstractmethod

from kworktracker.domain.user.value_object import TelegramId


class UserAdminsProvider(ABC):
    @abstractmethod
    def get(self) -> frozenset[TelegramId]:
        raise NotImplementedError
