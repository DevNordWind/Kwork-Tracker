from dataclasses import dataclass

from .bot import BotConfig
from .db import DatabaseConfig, RedisConfig
from .kwork import KworkConfig
from .log import LoggingConfig


@dataclass(slots=True, frozen=True)
class Config:
    db: DatabaseConfig
    redis: RedisConfig
    bot: BotConfig
    kwork: KworkConfig
    log: LoggingConfig
