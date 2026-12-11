from abc import ABC, abstractmethod


class Text(ABC):
    @abstractmethod
    def __call__(self, key: str, **kwargs: object) -> str:
        raise NotImplementedError

    @abstractmethod
    def is_key_exist(self, key: str) -> bool:
        raise NotImplementedError


class TranslatorHub(ABC):
    @abstractmethod
    def __call__(self) -> Text:
        raise NotImplementedError
