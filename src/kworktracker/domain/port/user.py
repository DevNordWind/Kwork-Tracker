from abc import ABC, abstractmethod

from kworktracker.domain.value_object.user import TelegramId


class UserAdminsProvider(ABC):
    @abstractmethod
    def get(self) -> frozenset[TelegramId]:
        raise NotADirectoryError
