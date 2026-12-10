from __future__ import annotations

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages
from db import repositories
from handlers.client import router
from services import normalize_text
from states import ClientStates
from texts import messages


@router.message(ClientStates.register_choose_language)
async def registration_choose_language(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    text = normalize_text(message.text)

    language_map = {
        i18n.btn("rus_language", Languages.RUS): Languages.RUS,
        i18n.btn("eng_language", Languages.RUS): Languages.ENG,
        i18n.btn("tatar_language", Languages.RUS): Languages.TAT,
        i18n.btn("chinese_language", Languages.RUS): Languages.CHINESE,
    }
    new_language = language_map.get(text)

    if new_language is None:
        await message.answer(
            text=messages.CHANGE_LANGUAGE,
            reply_markup=keyboards.registration_choose_language(),
        )
        return

    await repositories.edit_client_language(session, message.from_user.id, new_language)
    await state.set_state(ClientStates.main_menu)
    await message.answer(
        text=i18n.msg("MAIN_MENU", new_language),
        reply_markup=keyboards.client_main_menu(new_language),
    )
