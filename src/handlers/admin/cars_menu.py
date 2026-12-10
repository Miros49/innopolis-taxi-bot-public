from __future__ import annotations

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages, TaxiClass, car_info_max_len, resolve_taxi_class
from db import repositories
from handlers.admin import router
from handlers.admin.utils import send_list_with_header
from services import normalize_text
from states import AdminStates


async def show_cars_menu(message: Message, session: AsyncSession) -> None:
    language = Languages.RUS
    cars = await repositories.get_cars(session)
    await send_list_with_header(
        message,
        header=i18n.msg("CARS_MENU", language),
        items=cars,
        render_item=lambda car: (
            f"{keyboards.taxi_class_label(car.taxi_class, language)} · {car.car_info}\n"
        ),
        reply_markup=keyboards.cars_menu(language=language),
    )


@router.message(AdminStates.cars_menu)
async def cars_menu(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.main_menu)
        await message.answer(
            text=i18n.msg("ADMIN_MAIN_MENU", language),
            reply_markup=keyboards.admin_main_menu(language),
        )
        return

    if text == i18n.btn("add_car", language):
        await state.set_state(AdminStates.add_car)
        await message.answer(
            text=i18n.msg("CHOOSE_CAR_CLASS", language),
            reply_markup=keyboards.taxi_class_kb(language),
        )
        return

    if text == i18n.btn("delete_car", language):
        await state.set_state(AdminStates.delete_car)
        cars = await repositories.get_active_cars_info(session)
        await message.answer(
            text=i18n.msg("CHOICE_CAR_FOR_DELETING", language),
            reply_markup=keyboards.delete_cars_kb(cars, language=language),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.cars_menu(language=language),
    )


@router.message(AdminStates.add_car)
async def add_car(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.cars_menu)
        await show_cars_menu(message, session)
        return

    class_map = {
        i18n.btn("econom_class", language): TaxiClass.ECONOM,
        i18n.btn("comfort_class", language): TaxiClass.COMFORT,
    }
    selected_taxi_class = class_map.get(text)
    if not selected_taxi_class:
        await message.answer(
            text=i18n.msg("USE_ONLY_BUTTONS", language),
            reply_markup=keyboards.taxi_class_kb(language),
        )
        return

    await state.update_data(car_taxi_class=selected_taxi_class.value)
    await state.set_state(AdminStates.add_car_info)
    await message.answer(
        text=i18n.msg("SEND_CAR_INFO", language),
        reply_markup=keyboards.back(language=language),
    )


@router.message(AdminStates.add_car_info)
async def add_car_info(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.add_car)
        await message.answer(
            text=i18n.msg("CHOOSE_CAR_CLASS", language),
            reply_markup=keyboards.taxi_class_kb(language),
        )
        return

    if not text or len(text) > car_info_max_len:
        await message.answer(i18n.msg("CAR_INFO_MAX_LEN", language, max_len=car_info_max_len))
        return

    data = await state.get_data()
    taxi_class = resolve_taxi_class(data.get("car_taxi_class")).value

    await repositories.add_car(session, car_info=text, taxi_class=taxi_class)
    await message.answer(i18n.msg("CAR_ADDED", language))
    await state.set_state(AdminStates.cars_menu)
    await show_cars_menu(message, session)


@router.message(AdminStates.delete_car)
async def delete_car(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.cars_menu)
        await show_cars_menu(message, session)
        return

    cars = await repositories.get_active_cars_info(session)

    if text not in cars:
        await message.answer(
            text=i18n.msg("USE_ONLY_BUTTONS", language),
            reply_markup=keyboards.delete_cars_kb(cars, language=language),
        )
        return

    await repositories.delete_car(session, text)
    await message.answer(i18n.msg("CAR_DELETED", language))
    await state.set_state(AdminStates.cars_menu)
    await show_cars_menu(message, session)
