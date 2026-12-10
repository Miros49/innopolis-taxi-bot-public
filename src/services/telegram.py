from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode

from config import Settings


def create_bot(settings: Settings) -> Bot:
    session = None
    if settings.telegram_proxy_url is not None:
        session = AiohttpSession(proxy=settings.telegram_proxy_url.get_secret_value())

    return Bot(
        token=settings.token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
