from __future__ import annotations

import asyncio

import structlog
from aiogram import Dispatcher
from aiogram.fsm.storage.base import DefaultKeyBuilder
from aiogram.fsm.storage.redis import RedisStorage

from config import settings
from db import create_engine, create_sessionmaker
from handlers import admin_router, client_router, common_router
from log_config import setup_logging
from middlewares import DbSessionMiddleware
from services.bootstrap import bootstrap_data
from services.telegram import create_bot


async def main() -> None:
    setup_logging(settings.log_level)
    logger = structlog.get_logger("innopolis_taxi_bot")

    engine = create_engine(settings.database_dsn)
    sessionmaker = create_sessionmaker(engine)

    async with sessionmaker() as session:
        await bootstrap_data(session)

    storage = RedisStorage.from_url(
        settings.redis_dsn, key_builder=DefaultKeyBuilder(with_destiny=True)
    )
    dp = Dispatcher(storage=storage)
    dp.update.middleware(DbSessionMiddleware(sessionmaker))

    dp.include_router(common_router)
    dp.include_router(admin_router)
    dp.include_router(client_router)

    bot = create_bot(settings)

    try:
        logger.info("bot_startup")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        logger.info("bot_shutdown")
        await storage.close()
        await bot.session.close()
        await engine.dispose()


def run() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run()
