from collections.abc import AsyncIterator

import orjson
from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


class TestSqlAlchemyProvider(Provider):
    def __init__(self, connection_string: str) -> None:
        super().__init__()
        self.connection_string = connection_string

    @provide(scope=Scope.APP)
    async def engine(self) -> AsyncEngine:
        return create_async_engine(
            url=self.connection_string,
            json_serializer=lambda obj: orjson.dumps(obj).decode(),  # type: ignore[implicit-any-lambda]
            json_deserializer=orjson.loads,
        )

    @provide(scope=Scope.REQUEST)
    async def get_connection(
        self, engine: AsyncEngine
    ) -> AsyncIterator[AsyncConnection]:
        connection = await engine.connect()
        outer_transaction = await connection.begin()
        try:
            yield connection
        finally:
            if outer_transaction.is_active:
                await outer_transaction.rollback()
            await connection.close()

    @provide(scope=Scope.REQUEST)
    async def get_session_maker(
        self, connection: AsyncConnection
    ) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker[AsyncSession](
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

    @provide(scope=Scope.REQUEST)
    async def get_session(
        self, maker: async_sessionmaker[AsyncSession]
    ) -> AsyncIterator[AsyncSession]:
        async with maker() as session:
            yield session
