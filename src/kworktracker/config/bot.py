from dataclasses import dataclass

from kworktracker.domain.value_object.user import TelegramId


@dataclass(slots=True, frozen=True)
class BotConfig:
    token: str

    admins: frozenset[TelegramId]
