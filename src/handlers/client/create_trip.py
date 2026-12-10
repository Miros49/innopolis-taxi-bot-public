from __future__ import annotations

import structlog
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import (
    Languages,
    TaxiClass,
    additional_info_max_len,
    date_max_len,
    point_name_max_len,
    resolve_taxi_class,
    settings,
)
from db import repositories
from handlers.client import router
from services import find_route, get_price_for_trip, normalize_text, parse_time
from states import ClientStates

logger = structlog.get_logger(__name__)


def _taxi_class_from_button(text: str | None, language: int) -> TaxiClass | None:
    mapping = {
        i18n.btn("econom_class", language): TaxiClass.ECONOM,
        i18n.btn("comfort_class", language): TaxiClass.COMFORT,
    }
    return mapping.get(text)


def _alternative_taxi_class(taxi_class: TaxiClass) -> TaxiClass:
    if taxi_class == TaxiClass.ECONOM:
        return TaxiClass.COMFORT
    return TaxiClass.ECONOM


async def _continue_with_selected_taxi_class(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    language: int,
    selected_taxi_class: TaxiClass,
) -> None:
    await state.update_data(taxi_class=selected_taxi_class.value)
    data = await state.get_data()

    trip_time = data.get("time")
    if not isinstance(trip_time, str) or not parse_time(trip_time):
        await state.set_state(ClientStates.send_time)
        await message.answer(
            text=i18n.msg("SEND_TIME", language),
            reply_markup=keyboards.back(language),
        )
        return

    route = await find_route(
        session,
        data.get("departure_point", ""),
        data.get("arrival_point", ""),
    )
    if not route:
        await state.update_data(price=None)
        await state.set_state(ClientStates.send_additional_info)
        await message.answer(
            text=i18n.msg("SEND_ADDITIONAL_INFO", language),
            reply_markup=keyboards.skip_kb(language),
        )
        return

    price = get_price_for_trip(route, trip_time, selected_taxi_class)
    await state.update_data(price=price)
    await state.set_state(ClientStates.continue_with_price)
    await message.answer(
        text=i18n.msg("TRIP_PRICE", language, price=price),
        reply_markup=keyboards.yes_or_no_kb(language),
    )


@router.message(ClientStates.send_departure_point)
async def send_departure_point(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.main_menu)
        await message.answer(
            text=i18n.msg("MAIN_MENU", language),
            reply_markup=keyboards.client_main_menu(language),
        )
        return

    if not text:
        await message.answer(
            text=i18n.msg("SEND_DEPARTURE_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    if len(text) > point_name_max_len:
        await message.answer(i18n.msg("LEN_ERROR", language, max_len=point_name_max_len))
        return

    await state.update_data(departure_point=text)
    await state.set_state(ClientStates.send_arrival_point)
    await message.answer(
        text=i18n.msg("SEND_ARRIVAL_POINT", language),
        reply_markup=keyboards.back(language),
    )


@router.message(ClientStates.send_arrival_point)
async def send_arrival_point(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.send_departure_point)
        await message.answer(
            text=i18n.msg("SEND_DEPARTURE_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    if not text:
        await message.answer(
            text=i18n.msg("SEND_ARRIVAL_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    if len(text) > point_name_max_len:
        await message.answer(i18n.msg("LEN_ERROR", language, max_len=point_name_max_len))
        return

    await state.update_data(arrival_point=text)

    data = await state.get_data()
    route = await find_route(
        session,
        data.get("departure_point", ""),
        data.get("arrival_point", ""),
    )

    if not route:
        await state.set_state(ClientStates.continue_without_price)
        await message.answer(
            text=i18n.msg("CONTINUE_WITHOUT_PRICE", language),
            reply_markup=keyboards.yes_or_no_kb(language),
        )
        return

    await state.set_state(ClientStates.send_date)
    await message.answer(
        text=i18n.msg("SEND_DATE", language),
        reply_markup=keyboards.back(language),
    )


@router.message(ClientStates.continue_without_price)
async def continue_without_price(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("yes", language):
        await state.set_state(ClientStates.send_date)
        await message.answer(
            text=i18n.msg("SEND_DATE", language),
            reply_markup=keyboards.back(language),
        )
        return

    if text == i18n.btn("no", language):
        await message.answer(i18n.msg("ORDER_CREATION_CANCELED", language))
        await state.set_state(ClientStates.main_menu)
        await message.answer(
            text=i18n.msg("MAIN_MENU", language),
            reply_markup=keyboards.client_main_menu(language),
        )
        return

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.send_arrival_point)
        await message.answer(
            text=i18n.msg("SEND_ARRIVAL_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.yes_or_no_kb(language),
    )


@router.message(ClientStates.send_date)
async def send_date(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.send_arrival_point)
        await message.answer(
            text=i18n.msg("SEND_ARRIVAL_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    if not text:
        await message.answer(
            text=i18n.msg("SEND_DATE", language),
            reply_markup=keyboards.back(language),
        )
        return

    if len(text) > date_max_len:
        await message.answer(i18n.msg("LEN_ERROR", language, max_len=date_max_len))
        return

    await state.update_data(date=text)
    await state.set_state(ClientStates.send_time)
    await message.answer(
        text=i18n.msg("SEND_TIME", language),
        reply_markup=keyboards.back(language),
    )


@router.message(ClientStates.send_time)
async def send_time(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.send_date)
        await message.answer(
            text=i18n.msg("SEND_DATE", language),
            reply_markup=keyboards.back(language),
        )
        return

    if not text or not parse_time(text):
        await message.answer(i18n.msg("WRONG_TIME_FORMAT", language))
        return

    await state.update_data(time=text)
    await state.set_state(ClientStates.choose_taxi_class)
    await message.answer(
        text=i18n.msg("CHOOSE_TAXI_CLASS", language),
        reply_markup=keyboards.taxi_class_kb(language),
    )


@router.message(ClientStates.choose_taxi_class)
async def choose_taxi_class(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.send_time)
        await message.answer(
            text=i18n.msg("SEND_TIME", language),
            reply_markup=keyboards.back(language),
        )
        return

    selected_taxi_class = _taxi_class_from_button(text, language)
    if not selected_taxi_class:
        await message.answer(
            text=i18n.msg("USE_ONLY_BUTTONS", language),
            reply_markup=keyboards.taxi_class_kb(language),
        )
        return

    selected_class_cars = await repositories.get_cars(session, taxi_class=selected_taxi_class.value)
    if selected_class_cars:
        await _continue_with_selected_taxi_class(
            message,
            state,
            session,
            language,
            selected_taxi_class,
        )
        return

    alternative_taxi_class = _alternative_taxi_class(selected_taxi_class)
    alternative_class_cars = await repositories.get_cars(
        session, taxi_class=alternative_taxi_class.value
    )
    if alternative_class_cars:
        await state.update_data(
            requested_taxi_class=selected_taxi_class.value,
            alternative_taxi_class=alternative_taxi_class.value,
        )
        await state.set_state(ClientStates.confirm_alternative_taxi_class)
        await message.answer(
            text=i18n.msg(
                "TAXI_CLASS_UNAVAILABLE",
                language,
                taxi_class=keyboards.taxi_class_label(selected_taxi_class.value, language),
                alternative_class=keyboards.taxi_class_label(
                    alternative_taxi_class.value, language
                ),
            ),
            reply_markup=keyboards.yes_or_no_kb(language),
        )
        return

    await message.answer(i18n.msg("NO_CARS_ANY_CLASS", language))
    await _continue_with_selected_taxi_class(
        message,
        state,
        session,
        language,
        selected_taxi_class,
    )


@router.message(ClientStates.confirm_alternative_taxi_class)
async def confirm_alternative_taxi_class(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.choose_taxi_class)
        await message.answer(
            text=i18n.msg("CHOOSE_TAXI_CLASS", language),
            reply_markup=keyboards.taxi_class_kb(language),
        )
        return

    data = await state.get_data()
    requested_taxi_class = resolve_taxi_class(data.get("requested_taxi_class"))
    alternative_taxi_class = resolve_taxi_class(data.get("alternative_taxi_class"))

    if text == i18n.btn("yes", language):
        selected_taxi_class = alternative_taxi_class
    elif text == i18n.btn("no", language):
        selected_taxi_class = requested_taxi_class
    else:
        await message.answer(
            text=i18n.msg("USE_ONLY_BUTTONS", language),
            reply_markup=keyboards.yes_or_no_kb(language),
        )
        return

    await _continue_with_selected_taxi_class(
        message,
        state,
        session,
        language,
        selected_taxi_class,
    )


@router.message(ClientStates.continue_with_price)
async def continue_with_price(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("yes", language):
        await state.set_state(ClientStates.send_additional_info)
        await message.answer(
            text=i18n.msg("SEND_ADDITIONAL_INFO", language),
            reply_markup=keyboards.skip_kb(language),
        )
        return

    if text == i18n.btn("no", language):
        await message.answer(i18n.msg("ORDER_CREATION_CANCELED", language))
        await state.set_state(ClientStates.main_menu)
        await message.answer(
            text=i18n.msg("MAIN_MENU", language),
            reply_markup=keyboards.client_main_menu(language),
        )
        return

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.choose_taxi_class)
        await message.answer(
            text=i18n.msg("CHOOSE_TAXI_CLASS", language),
            reply_markup=keyboards.taxi_class_kb(language),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.yes_or_no_kb(language),
    )


@router.message(ClientStates.send_additional_info)
async def send_additional_info(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    if not message.from_user:
        return

    language = await repositories.get_client_language(session, message.from_user.id)

    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(ClientStates.send_time)
        await message.answer(
            text=i18n.msg("SEND_TIME", language),
            reply_markup=keyboards.back(language),
        )
        return

    if not text:
        await message.answer(
            text=i18n.msg("SEND_ADDITIONAL_INFO", language),
            reply_markup=keyboards.skip_kb(language),
        )
        return

    if len(text) > additional_info_max_len:
        await message.answer(i18n.msg("LEN_ERROR", language, max_len=additional_info_max_len))
        return

    data = await state.get_data()
    departure_point = data.get("departure_point")
    arrival_point = data.get("arrival_point")
    trip_date = data.get("date")
    trip_time = data.get("time")
    taxi_class = resolve_taxi_class(data.get("taxi_class")).value

    if not all(
        isinstance(value, str) and value.strip()
        for value in (departure_point, arrival_point, trip_date, trip_time)
    ):
        await state.set_state(ClientStates.send_departure_point)
        await message.answer(
            text=i18n.msg("SEND_DEPARTURE_POINT", language),
            reply_markup=keyboards.back(language),
        )
        return

    client = await repositories.get_client(session, message.from_user.id)
    if not client or not client.phone_number:
        await message.answer(i18n.msg("NO_PHONE_NUMBER", language))
        await state.set_state(ClientStates.main_menu)
        await message.answer(
            text=i18n.msg("MAIN_MENU", language),
            reply_markup=keyboards.client_main_menu(language),
        )
        return

    trip = await repositories.create_trip(
        session,
        departure_point=departure_point,
        arrival_point=arrival_point,
        time=trip_time,
        additional_info=(None if text == i18n.btn("skip", language) else text),
        client_id=message.from_user.id,
        price=data.get("price"),
        phone_number=client.phone_number,
        trip_date=trip_date,
        taxi_class=taxi_class,
    )

    for admin_id in settings.admin_ids:
        try:
            await message.bot.send_message(
                chat_id=admin_id,
                text=i18n.msg("NEW_ORDER", Languages.RUS),
            )
        except (TelegramForbiddenError, TelegramBadRequest) as exc:
            logger.warning(
                "cannot_notify_admin_about_new_order",
                admin_id=admin_id,
                trip_id=trip.id,
                error=str(exc),
            )
        except Exception:
            logger.exception(
                "unexpected_error_while_notifying_admin",
                admin_id=admin_id,
                trip_id=trip.id,
            )

    await state.set_state(ClientStates.main_menu)
    await message.answer(
        text=i18n.msg("TRIP_CREATED", language, trip_id=trip.id),
        reply_markup=keyboards.client_main_menu(language),
    )
