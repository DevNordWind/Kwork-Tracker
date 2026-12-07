import dature
from dishka import Provider, Scope, provide

from kworktracker.config import DatabaseConfig
from kworktracker.config.bot import BotConfig
from kworktracker.config.config import Config
from kworktracker.config.kwork import KworkConfig


class ConfigProvider(Provider):
    scope = Scope.APP

    @provide
    async def config(self) -> Config:
        return dature.load(dature.Toml11Source(file="config.toml"), schema=Config)

    @provide
    async def database_config(self, config: Config) -> DatabaseConfig:
        return config.db

    @provide
    async def bot(self, config: Config) -> BotConfig:
        return config.bot

    @provide
    async def kwork(self, config: Config) -> KworkConfig:
        return config.kwork
