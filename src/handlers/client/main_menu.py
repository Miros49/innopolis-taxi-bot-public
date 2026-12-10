from __future__ import annotations

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from db import repositories
from handlers.client import router
from services import normalize_text
from states import ClientStates


@router.message(ClientStates.main_menu)
async def main_menu(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)
    text = normalize_text(message.text)

    if text == i18n.btn("add_trip", language):
        client = await repositories.get_client(session, message.from_user.id)
        if not client or not client.phone_number:
            await message.answer(i18n.msg("NO_PHONE_NUMBER", language))
            return

        await state.set_state(ClientStates.send_departure_point)
        await message.answer(
            text=i18n.msg("SEND_DEPARTURE_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    if text == i18n.btn("settings", language):
        await state.set_state(ClientStates.settings)
        await message.answer(
            text=i18n.msg("SETTINGS", language),
            reply_markup=keyboards.settings_menu(language),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.client_main_menu(language),
    )
