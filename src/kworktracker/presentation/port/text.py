from abc import ABC, abstractmethod


class Text(ABC):
    @abstractmethod
    def __call__(self, key: str, **kwargs: object) -> str:
        raise NotImplementedError


class TranslatorHub(ABC):
    @abstractmethod
    def __call__(self) -> Text:
        raise NotImplementedError
