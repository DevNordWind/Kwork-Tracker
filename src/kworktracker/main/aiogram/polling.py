import asyncio
import logging

from aiogram import Bot
from dishka import make_async_container
from dishka.integrations.aiogram import setup_dishka

from kworktracker.config.config import Config
from kworktracker.infra.framework.sql_a.table import map_all
from kworktracker.main.ioc import PROVIDERS, AiogramAdaptersProvider
from kworktracker.presentation.aiogram import make_dispatcher

logger = logging.getLogger(__name__)


async def main() -> None:
    map_all()
    container = make_async_container(*PROVIDERS, AiogramAdaptersProvider())
    config = await container.get(Config)
    config.log.setup()

    bot = await container.get(Bot)
    dp = make_dispatcher()
    await bot.delete_webhook(drop_pending_updates=True)

    setup_dishka(container, dp)

    await dp.start_polling(bot)

    await container.close()


if __name__ == "__main__":
    from sys import platform

    if platform.startswith("win"):
        asyncio.run(main())
    else:
        import uvloop

        uvloop.run(main())
