from typing import override

from kworktracker.config.bot import BotConfig
from kworktracker.domain.user.port import UserAdminsProvider
from kworktracker.domain.user.value_object import TelegramId


class ConfigAdminsProvider(UserAdminsProvider):
    def __init__(self, config: BotConfig) -> None:
        self._config = config

    @override
    def get(self) -> frozenset[TelegramId]:
        return self._config.admins
