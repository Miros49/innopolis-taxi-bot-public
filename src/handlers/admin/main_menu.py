from __future__ import annotations

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages
from handlers.admin import router
from handlers.admin.cars_menu import show_cars_menu
from handlers.admin.orders_menu import show_orders
from handlers.admin.routes_menu import show_routes_menu
from services import normalize_text
from states import AdminStates


@router.message(AdminStates.main_menu)
async def admin_main_menu(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("cars_menu", language):
        await state.set_state(AdminStates.cars_menu)
        await show_cars_menu(message, session)
        return

    if text == i18n.btn("routes_menu", language):
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return

    if text == i18n.btn("orders", language):
        await state.set_state(AdminStates.orders_menu)
        await show_orders(message, session)
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.admin_main_menu(language),
    )
