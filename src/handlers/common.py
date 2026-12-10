from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages, settings
from db import repositories
from states import AdminStates, ClientStates
from texts import messages

router = Router(name="common")


@router.message(CommandStart())
async def start(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    if message.from_user and message.from_user.id in settings.admin_ids:
        await state.clear()
        await state.set_state(AdminStates.main_menu)
        await message.answer(
            text=i18n.msg("ADMIN_MAIN_MENU", Languages.RUS),
            reply_markup=keyboards.admin_main_menu(Languages.RUS),
        )
        return

    if not message.from_user:
        return

    client = await repositories.get_client(session, message.from_user.id)
    if not client:
        await repositories.add_client(session, message.from_user.id)
        await state.set_state(ClientStates.register_choose_language)
        await message.answer(
            text=messages.CHANGE_LANGUAGE,
            reply_markup=keyboards.registration_choose_language(),
        )
        return

    if await state.get_state() == ClientStates.register_choose_language.state:
        await message.answer(
            text=messages.CHANGE_LANGUAGE,
            reply_markup=keyboards.registration_choose_language(),
        )
        return

    await state.set_state(ClientStates.main_menu)
    await message.answer(
        text=i18n.msg("MAIN_MENU", client.language),
        reply_markup=keyboards.client_main_menu(client.language),
    )
