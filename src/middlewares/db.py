from __future__ import annotations

from aiogram import BaseMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


class DbSessionMiddleware(BaseMiddleware):
    def __init__(self, sessionmaker: async_sessionmaker[AsyncSession]):
        self._sessionmaker = sessionmaker

    async def __call__(self, handler, event, data):
        async with self._sessionmaker() as session:
            data["session"] = session
            return await handler(event, data)
