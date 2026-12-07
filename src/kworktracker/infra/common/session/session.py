from collections.abc import AsyncGenerator, Iterable, Sequence
from contextlib import asynccontextmanager
from typing import Any, override

import psycopg
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from kworktracker.app.common.exception import ConcurrencyError, InfraError
from kworktracker.app.common.port import DatabaseSession
from kworktracker.infra.common.session.mapper import IntegrityErrorMapper


def _constraint_name(e: IntegrityError) -> str | None:
    orig = e.orig
    if isinstance(orig, psycopg.Error):
        return orig.diag.constraint_name
    return None


@asynccontextmanager
async def _translate_errors() -> AsyncGenerator[None]:
    try:
        yield
    except StaleDataError as e:
        raise ConcurrencyError from e
    except IntegrityError as e:
        factory = IntegrityErrorMapper.to_domain(_constraint_name(e))
        if factory is None:
            raise InfraError from e
        raise factory() from e


class SqlADatabaseSession(DatabaseSession):
    __slots__ = ("__session",)

    def __init__(self, session: AsyncSession) -> None:
        self.__session: AsyncSession = session

    @override
    async def commit(self) -> None:
        async with _translate_errors():
            await self.__session.commit()

    @override
    async def flush(self, objects: Sequence[Any] | None = None) -> None:
        async with _translate_errors():
            await self.__session.flush(objects)

    @override
    async def rollback(self) -> None:
        await self.__session.rollback()

    @override
    async def refresh(
        self,
        instance: object,
        attribute_names: Iterable[str] | None = None,
        with_for_update: bool | None = None,
    ) -> None:
        await self.__session.refresh(
            instance, attribute_names, with_for_update=with_for_update
        )
