from typing import override

from kworktracker.config.bot import BotConfig
from kworktracker.domain.port.user import UserAdminsProvider
from kworktracker.domain.value_object.user import TelegramId


class ConfigAdminsProvider(UserAdminsProvider):
    def __init__(self, config: BotConfig) -> None:
        self._config = config

    @override
    def get(self) -> frozenset[TelegramId]:
        return self._config.admins
