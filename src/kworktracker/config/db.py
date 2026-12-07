from dataclasses import dataclass
from typing import Literal
from urllib.parse import quote

from sqlalchemy import URL


@dataclass(frozen=True, slots=True)
class SqlAlchemyConfig:
    echo: bool
    hide_parameters: bool
    pool_pre_ping: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class DatabaseConfig:
    db: str
    host: str
    port: int
    username: str
    password: str

    driver: Literal["psycopg"] = "psycopg"
    db_system: str = "postgresql"

    sql_alchemy: SqlAlchemyConfig

    @property
    def connection_str(self) -> str:
        return URL.create(
            drivername=f"{self.db_system}+{self.driver}",
            username=self.username,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.db,
        ).render_as_string(hide_password=False)


@dataclass(frozen=True, slots=True)
class RedisConfig:
    db: int
    host: str
    port: int
    password: str | None = None
    username: str | None = None

    @property
    def url(self) -> str:
        auth: str = ""

        if self.username is not None:
            auth += quote(self.username)

        if self.password is not None:
            auth += f":{quote(self.password)}"

        if auth:
            auth += "@"

        return f"redis://{auth}{self.host}:{self.port}/{self.db}"
