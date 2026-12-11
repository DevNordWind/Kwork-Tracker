from collections.abc import AsyncIterator

import orjson
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from dishka import Provider, Scope, provide
from kwork import Kwork
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from taskiq import AsyncBroker

from kworktracker.config import DatabaseConfig
from kworktracker.config.bot import BotConfig
from kworktracker.config.config import Config
from kworktracker.config.kwork import KworkConfig
from kworktracker.infra.framework.task_iq import make_broker


class SqlAlchemyProvider(Provider):
    @provide(scope=Scope.APP)
    async def engine(self, configuration: DatabaseConfig) -> AsyncEngine:
        return create_async_engine(
            url=configuration.connection_str,
            echo=configuration.sql_alchemy.echo,
            hide_parameters=configuration.sql_alchemy.hide_parameters,
            pool_pre_ping=configuration.sql_alchemy.pool_pre_ping,
            json_serializer=lambda obj: orjson.dumps(obj).decode(),  # type: ignore[implicit-any-lambda]
            json_deserializer=orjson.loads,
        )

    @provide(scope=Scope.REQUEST)
    async def session(
        self,
        engine: AsyncEngine,
    ) -> AsyncIterator[AsyncSession]:
        async with AsyncSession(engine) as session:
            yield session


class KworkProvider(Provider):
    scope = Scope.APP

    @provide
    async def kwork(self, config: KworkConfig) -> AsyncIterator[Kwork]:
        kwork = Kwork(
            login=config.login,
            password=config.password,
        )
        try:
            yield kwork
        finally:
            await kwork.close()


class TaskIqProvider(Provider):
    scope = Scope.APP

    @provide
    async def broker(self, config: Config) -> AsyncIterator[AsyncBroker]:
        broker = make_broker(config=config)
        await broker.startup()

        try:
            yield broker
        finally:
            await broker.shutdown()


class AiogramProvider(Provider):
    scope = Scope.APP

    @provide
    async def bot(self, config: BotConfig) -> AsyncIterator[Bot]:
        bot = Bot(
            token=config.token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
            session=AiohttpSession(
                json_loads=orjson.loads,
                # pyrefly: ignore[implicit-any-lambda]
                json_dumps=lambda obj: orjson.dumps(obj).decode(),
            ),
        )
        try:
            yield bot
        finally:
            await bot.session.close()
