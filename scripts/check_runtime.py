"""Check deployment dependencies and bot identity without starting polling."""

import asyncio
import os
import sys

from redis.asyncio import Redis
from sqlalchemy import text

from config import settings
from db import create_engine
from services.telegram import create_bot


async def check_runtime() -> None:
    engine = create_engine(settings.database_dsn)
    redis = Redis.from_url(
        settings.redis_dsn,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )
    bot = None
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
            revision = await connection.scalar(text("SELECT version_num FROM alembic_version"))
        print(f"PostgreSQL ready; migration={revision}", flush=True)

        role = await redis.role()
        if role[0] != "master":
            raise RuntimeError("Redis is not a writable primary")
        if not await redis.set("healthcheck:deployment", "ok", ex=60):
            raise RuntimeError("Redis write check failed")
        print("Redis ready; role=master, write=OK", flush=True)

        bot = create_bot(settings)
        me = await asyncio.wait_for(bot.get_me(), timeout=20)
        expected = os.environ.get("EXPECTED_BOT_USERNAME", "").lstrip("@")
        if expected and (me.username or "").casefold() != expected.casefold():
            raise RuntimeError("Bot identity does not match EXPECTED_BOT_USERNAME")
        webhook = await asyncio.wait_for(bot.get_webhook_info(), timeout=20)
        if webhook.url:
            raise RuntimeError("A webhook is configured; polling must not start")
        print(f"Telegram ready; bot=@{me.username}, webhook=none", flush=True)
    finally:
        if bot is not None:
            await bot.session.close()
        await redis.aclose()
        await engine.dispose()


if __name__ == "__main__":
    try:
        asyncio.run(check_runtime())
    except Exception as error:
        # Exception messages can contain proxy credentials or request URLs with tokens.
        print(f"Runtime check failed: {type(error).__name__}", file=sys.stderr)
        raise SystemExit(1) from None
