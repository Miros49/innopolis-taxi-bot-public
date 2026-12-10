from __future__ import annotations

import structlog
from aiogram import F
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages, TaxiClass, TripState, settings
from db import repositories
from handlers.admin import router
from services import normalize_text
from states import AdminStates

logger = structlog.get_logger(__name__)

ORDER_STATE_ALL = 100
ORDER_CLASS_ALL = "all"
SUPPORTED_ORDER_STATES = {
    ORDER_STATE_ALL,
    TripState.WAIT_FOR_CAR_ASSIGN,
    TripState.CAR_ASSIGNED,
    TripState.NO_CARS,
}
SUPPORTED_ORDER_CLASSES = {
    ORDER_CLASS_ALL,
    TaxiClass.ECONOM.value,
    TaxiClass.COMFORT.value,
}


def _parse_filters(
    *,
    callback_data: str,
    prefix: str,
    state_token: str,
    class_token: str,
) -> tuple[int, str] | None:
    try:
        state_filter = int(state_token)
    except ValueError:
        logger.warning("invalid_callback_payload", callback_data=callback_data, prefix=prefix)
        return None

    if state_filter not in SUPPORTED_ORDER_STATES:
        logger.warning("unsupported_orders_filter", state_filter=state_filter)
        return None
    if class_token not in SUPPORTED_ORDER_CLASSES:
        logger.warning("unsupported_orders_filter", class_filter=class_token)
        return None
    return state_filter, class_token


def _parse_orders_filter_payload(data: str) -> tuple[int, str] | None:
    parts = data.split("_")
    if len(parts) != 3:
        logger.warning("invalid_callback_payload", callback_data=data, prefix="orders_")
        return None
    return _parse_filters(
        callback_data=data,
        prefix="orders_",
        state_token=parts[1],
        class_token=parts[2],
    )


def _parse_order_payload(data: str) -> tuple[int, int, str] | None:
    parts = data.split("_")
    if len(parts) == 2:
        try:
            return int(parts[1]), ORDER_STATE_ALL, ORDER_CLASS_ALL
        except ValueError:
            logger.warning("invalid_callback_payload", callback_data=data, prefix="order_")
            return None

    if len(parts) != 4:
        logger.warning("invalid_callback_payload", callback_data=data, prefix="order_")
        return None

    try:
        trip_id = int(parts[1])
    except ValueError:
        logger.warning("invalid_callback_payload", callback_data=data, prefix="order_")
        return None

    filters = _parse_filters(
        callback_data=data,
        prefix="order_",
        state_token=parts[2],
        class_token=parts[3],
    )
    if filters is None:
        return None
    return trip_id, filters[0], filters[1]


def _parse_choose_payload(data: str) -> tuple[int, int, int, str] | None:
    payload = data.removeprefix("choose_")
    parts = payload.split("_")
    if len(parts) not in (2, 4):
        logger.warning("invalid_callback_payload", callback_data=data, prefix="choose_")
        return None

    try:
        trip_id = int(parts[0])
        car_id = int(parts[1])
    except ValueError:
        logger.warning("invalid_callback_payload", callback_data=data, prefix="choose_")
        return None

    if len(parts) == 2:
        return trip_id, car_id, ORDER_STATE_ALL, ORDER_CLASS_ALL

    filters = _parse_filters(
        callback_data=data,
        prefix="choose_",
        state_token=parts[2],
        class_token=parts[3],
    )
    if filters is None:
        return None

    return trip_id, car_id, filters[0], filters[1]


def _parse_trip_with_filters_payload(
    data: str,
    *,
    prefix: str,
) -> tuple[int, int, str] | None:
    payload = data.removeprefix(prefix)
    parts = payload.split("_")
    if len(parts) not in (1, 3):
        logger.warning("invalid_callback_payload", callback_data=data, prefix=prefix)
        return None

    try:
        trip_id = int(parts[0])
    except ValueError:
        logger.warning("invalid_callback_payload", callback_data=data, prefix=prefix)
        return None

    if len(parts) == 1:
        return trip_id, ORDER_STATE_ALL, ORDER_CLASS_ALL

    filters = _parse_filters(
        callback_data=data,
        prefix=prefix,
        state_token=parts[1],
        class_token=parts[2],
    )
    if filters is None:
        return None
    return trip_id, filters[0], filters[1]


def _parse_back_to_orders_payload(data: str) -> tuple[int, str] | None:
    if data == "back_to_orders":
        return ORDER_STATE_ALL, ORDER_CLASS_ALL

    payload = data.removeprefix("back_to_orders_")
    parts = payload.split("_")
    if len(parts) != 2:
        logger.warning("invalid_callback_payload", callback_data=data, prefix="back_to_orders_")
        return None

    return _parse_filters(
        callback_data=data,
        prefix="back_to_orders_",
        state_token=parts[0],
        class_token=parts[1],
    )


async def _get_filtered_trips(
    session: AsyncSession,
    *,
    state_filter: int,
    class_filter: str,
) -> list:
    state_value = None if state_filter == ORDER_STATE_ALL else state_filter
    class_value = None if class_filter == ORDER_CLASS_ALL else class_filter
    return await repositories.get_trips_filtered(
        session,
        state=state_value,
        taxi_class=class_value,
    )


async def _render_orders_list(
    query: CallbackQuery,
    session: AsyncSession,
    *,
    language: int,
    state_filter: int,
    class_filter: str,
) -> None:
    if not query.message:
        return

    trips = await _get_filtered_trips(
        session,
        state_filter=state_filter,
        class_filter=class_filter,
    )
    try:
        await query.message.edit_text(
            text=i18n.msg("ORDERS_LIST", language),
            reply_markup=keyboards.orders_carousel(
                trips=trips,
                state_filter=state_filter,
                class_filter=class_filter,
                language=language,
            ),
        )
    except TelegramBadRequest as exc:
        logger.warning("cannot_edit_orders_list", callback_data=query.data, error=str(exc))


async def show_orders(message: Message, session: AsyncSession) -> None:
    language = Languages.RUS
    trips = await repositories.get_trips(session)
    if not trips:
        await message.answer(
            text=i18n.msg("NO_ORDERS", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    await message.answer(
        text=i18n.msg("ORDERS_MENU", language),
        reply_markup=keyboards.back(language=language),
    )
    await message.answer(
        text=i18n.msg("ORDERS_LIST", language),
        reply_markup=keyboards.orders_carousel(
            trips,
            state_filter=ORDER_STATE_ALL,
            class_filter=ORDER_CLASS_ALL,
            language=language,
        ),
    )


@router.message(AdminStates.orders_menu)
async def orders_menu(message: Message, state: FSMContext) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.main_menu)
        await message.answer(
            text=i18n.msg("ADMIN_MAIN_MENU", language),
            reply_markup=keyboards.admin_main_menu(language),
        )
        return


@router.callback_query(F.data.startswith("orders_"))
async def edit_orders_filter(query: CallbackQuery, session: AsyncSession) -> None:
    if not query.from_user or query.from_user.id not in settings.admin_ids:
        return
    if not query.message:
        return

    language = Languages.RUS
    parsed = _parse_orders_filter_payload(query.data or "")
    if parsed is None:
        return
    state_filter, class_filter = parsed

    await _render_orders_list(
        query,
        session,
        language=language,
        state_filter=state_filter,
        class_filter=class_filter,
    )


@router.callback_query(F.data.startswith("order_"))
async def choice_order(query: CallbackQuery, session: AsyncSession) -> None:
    if not query.from_user or query.from_user.id not in settings.admin_ids:
        return
    if not query.message:
        return

    language = Languages.RUS
    parsed_order = _parse_order_payload(query.data or "")
    if parsed_order is None:
        return
    trip_id, state_filter, class_filter = parsed_order

    trip = await repositories.get_trip(session, trip_id)

    if not trip:
        return

    text = i18n.msg("ORDER_CARD_HEADER", language, trip_id=trip.id) + "\n\n" + i18n.msg(
        "TRIP_INFO",
        language,
        departure_point=trip.departure_point,
        arrival_point=trip.arrival_point,
        date=trip.date,
        time=trip.time,
        additional_info=trip.additional_info or i18n.msg("NOT_SPECIFIED", language),
    )

    text += "\n\n" + i18n.msg(
        "ORDER_CARD_STATUS",
        language,
        status=keyboards.trip_state_label(trip.state, language),
    )
    text += "\n" + i18n.msg(
        "ORDER_CARD_CLASS",
        language,
        taxi_class=keyboards.taxi_class_label(trip.taxi_class, language),
    )
    text += (
        "\n" + i18n.msg("ORDER_CARD_PRICE", language, price=trip.price)
        if trip.price
        else "\n" + i18n.msg("ORDER_CARD_PRICE_UNAVAILABLE", language)
    )
    text += "\n" + i18n.msg("ORDER_CARD_PHONE", language, phone_number=trip.phone_number)

    try:
        if query.bot:
            member = await query.bot.get_chat_member(trip.client_id, trip.client_id)
            username = member.user.username
            if username:
                text += "\n" + i18n.msg("ORDER_CARD_TELEGRAM", language, username=username)
    except TelegramBadRequest as exc:
        logger.debug("cannot_read_client_username", trip_id=trip.id, error=str(exc))

    text += "\n" + i18n.msg(
        "ORDER_CARD_CAR",
        language,
        car_info=trip.car.car_info if trip.car else i18n.msg("ORDER_CARD_CAR_NONE", language),
    )

    if trip.state in (TripState.WAIT_FOR_CAR_ASSIGN, TripState.NO_CARS):
        cars = await repositories.get_cars(session, taxi_class=trip.taxi_class)
        text += "\n" + i18n.msg("ORDER_CARD_AVAILABLE_CARS", language, cars_count=len(cars))
        kb = keyboards.choose_car_for_trip(
            trip_id=trip.id,
            cars=cars,
            language=language,
            state_filter=state_filter,
            class_filter=class_filter,
        )
    elif trip.state == TripState.CAR_ASSIGNED:
        kb = keyboards.cancel_car_assign(
            trip_id=trip.id,
            language=language,
            state_filter=state_filter,
            class_filter=class_filter,
        )
    else:
        return

    try:
        await query.message.edit_text(text=text, reply_markup=kb)
    except TelegramBadRequest as exc:
        logger.warning("cannot_edit_order_message", trip_id=trip.id, error=str(exc))


@router.callback_query(F.data.startswith("choose_"))
async def choose_car(query: CallbackQuery, session: AsyncSession) -> None:
    if not query.from_user or query.from_user.id not in settings.admin_ids:
        return
    if not query.message:
        return

    language = Languages.RUS
    parsed = _parse_choose_payload(query.data or "")
    if not parsed:
        return
    trip_id, car_id, state_filter, class_filter = parsed

    trip = await repositories.get_trip(session, trip_id)
    car = await repositories.get_car(session, car_id)

    if not trip or not car:
        return

    await repositories.update_trip(session, trip_id, car_id=car.id, state=TripState.CAR_ASSIGNED)

    if query.bot:
        try:
            await query.bot.send_message(
                chat_id=trip.client_id,
                text=i18n.msg("YOUR_CAR_IS", language, trip_id=trip.id, car_info=car.car_info),
            )
        except TelegramForbiddenError as exc:
            logger.warning(
                "cannot_notify_client_car_assigned",
                trip_id=trip.id,
                client_id=trip.client_id,
                error=str(exc),
            )

    try:
        await query.answer(i18n.msg("CAR_ASSIGNED", language))
    except TelegramBadRequest as exc:
        logger.debug("cannot_answer_callback", callback_data=query.data, error=str(exc))

    await _render_orders_list(
        query,
        session,
        language=language,
        state_filter=state_filter,
        class_filter=class_filter,
    )


@router.callback_query(F.data.startswith("no_cars_"))
async def no_cars(query: CallbackQuery, session: AsyncSession) -> None:
    if not query.from_user or query.from_user.id not in settings.admin_ids:
        return
    if not query.message:
        return

    language = Languages.RUS
    parsed = _parse_trip_with_filters_payload(query.data or "", prefix="no_cars_")
    if parsed is None:
        return
    trip_id, state_filter, class_filter = parsed

    trip = await repositories.get_trip(session, trip_id)

    if not trip or trip.state in (TripState.CAR_ASSIGNED, TripState.NO_CARS):
        return

    await repositories.update_trip(session, trip_id, state=TripState.NO_CARS)

    if query.bot:
        try:
            await query.bot.send_message(
                chat_id=trip.client_id,
                text=i18n.msg("NO_CARS_FOR_YOUR_TRIP", language, trip_id=trip.id),
            )
        except TelegramForbiddenError as exc:
            logger.warning(
                "cannot_notify_client_no_cars",
                trip_id=trip.id,
                client_id=trip.client_id,
                error=str(exc),
            )

    try:
        await query.answer(i18n.msg("ADMIN_NO_CARS", language))
    except TelegramBadRequest as exc:
        logger.debug("cannot_answer_callback", callback_data=query.data, error=str(exc))

    await _render_orders_list(
        query,
        session,
        language=language,
        state_filter=state_filter,
        class_filter=class_filter,
    )


@router.callback_query(F.data.startswith("cancel_car_assign_"))
async def cancel_car_assign(query: CallbackQuery, session: AsyncSession) -> None:
    if not query.from_user or query.from_user.id not in settings.admin_ids:
        return
    if not query.message:
        return

    language = Languages.RUS
    parsed = _parse_trip_with_filters_payload(query.data or "", prefix="cancel_car_assign_")
    if parsed is None:
        return
    trip_id, state_filter, class_filter = parsed

    await repositories.update_trip(
        session,
        trip_id,
        car_id=None,
        state=TripState.WAIT_FOR_CAR_ASSIGN,
    )

    trip = await repositories.get_trip(session, trip_id)
    if not trip:
        return

    if query.bot:
        try:
            await query.bot.send_message(
                chat_id=trip.client_id,
                text=i18n.msg("CLIENT_CAR_ASSIGNED_CANCELED", language, trip_id=trip_id),
            )
        except TelegramForbiddenError as exc:
            logger.warning(
                "cannot_notify_client_car_unassigned",
                trip_id=trip_id,
                client_id=trip.client_id,
                error=str(exc),
            )

    try:
        await query.answer(i18n.msg("CAR_ASSIGNED_CANCELED", language))
    except TelegramBadRequest as exc:
        logger.debug("cannot_answer_callback", callback_data=query.data, error=str(exc))

    await _render_orders_list(
        query,
        session,
        language=language,
        state_filter=state_filter,
        class_filter=class_filter,
    )


@router.callback_query(F.data.startswith("back_to_orders"))
async def back_to_orders(query: CallbackQuery, session: AsyncSession) -> None:
    if not query.from_user or query.from_user.id not in settings.admin_ids:
        return
    if not query.message:
        return

    language = Languages.RUS
    parsed = _parse_back_to_orders_payload(query.data or "")
    if parsed is None:
        return
    state_filter, class_filter = parsed

    await _render_orders_list(
        query,
        session,
        language=language,
        state_filter=state_filter,
        class_filter=class_filter,
    )
