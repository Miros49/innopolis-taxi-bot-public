from __future__ import annotations

from collections.abc import Iterable

from aiogram.types import Message, ReplyKeyboardMarkup


async def send_list_with_header(
    message: Message,
    header: str,
    items: Iterable,
    render_item,
    reply_markup: ReplyKeyboardMarkup | None = None,
    chunk_limit: int = 3500,
) -> None:
    text = header
    has_items = False

    for item in items:
        has_items = True
        line = render_item(item)
        if len(text) + len(line) > chunk_limit:
            await message.answer(text)
            text = ""
        text += line

    if not has_items:
        text = header

    await message.answer(text, reply_markup=reply_markup)
