from dataclasses import dataclass

from kworktracker.domain.user.value_object import TelegramId


@dataclass(slots=True, frozen=True)
class BotConfig:
    token: str

    admins: frozenset[TelegramId]
