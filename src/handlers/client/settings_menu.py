from __future__ import annotations

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages
from db import repositories
from handlers.client import router
from services import check_phone_number, normalize_text
from states import ClientStates
from texts import messages


@router.message(ClientStates.settings)
async def settings_menu(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)
    text = normalize_text(message.text)

    if text == i18n.btn("edit_phone_number", language):
        await state.set_state(ClientStates.send_phone_number)
        await message.answer(
            text=i18n.msg("SEND_PHONE_NUMBER", language),
            reply_markup=keyboards.back(language),
        )
        return

    if text == i18n.btn("change_language", language):
        await state.set_state(ClientStates.change_language)
        await message.answer(
            text=messages.CHANGE_LANGUAGE,
            reply_markup=keyboards.languages(language),
        )
        return

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.main_menu)
        await message.answer(
            text=i18n.msg("MAIN_MENU", language),
            reply_markup=keyboards.client_main_menu(language),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.settings_menu(language),
    )


@router.message(ClientStates.send_phone_number)
async def edit_phone_number(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.settings)
        await message.answer(
            text=i18n.msg("SETTINGS", language),
            reply_markup=keyboards.settings_menu(language),
        )
        return

    if not text or not check_phone_number(text):
        await message.answer(i18n.msg("WRONG_PHONE_NUMBER_FORMAT", language))
        return

    await repositories.edit_client_phone_number(session, message.from_user.id, text)
    await state.set_state(ClientStates.settings)
    await message.answer(
        text=i18n.msg("SETTINGS", language),
        reply_markup=keyboards.settings_menu(language),
    )


@router.message(ClientStates.change_language)
async def change_language(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.settings)
        await message.answer(
            text=i18n.msg("SETTINGS", language),
            reply_markup=keyboards.settings_menu(language),
        )
        return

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
            reply_markup=keyboards.languages(language),
        )
        return

    await repositories.edit_client_language(session, message.from_user.id, new_language)
    await state.set_state(ClientStates.settings)
    await message.answer(
        text=i18n.msg("SETTINGS", new_language),
        reply_markup=keyboards.settings_menu(new_language),
    )
