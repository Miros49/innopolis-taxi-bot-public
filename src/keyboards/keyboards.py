from __future__ import annotations

from typing import Iterable

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

import config
import i18n
from db.models import Trip


def taxi_class_label(taxi_class: str, language: int) -> str:
    resolved = config.resolve_taxi_class(taxi_class)
    if resolved == config.TaxiClass.COMFORT:
        return i18n.btn("comfort_class", language)
    return i18n.btn("econom_class", language)


def taxi_class_short_label(taxi_class: str) -> str:
    resolved = config.resolve_taxi_class(taxi_class)
    if resolved == config.TaxiClass.COMFORT:
        return "К"
    return "Э"


def trip_state_icon(state: int) -> str:
    return {
        config.TripState.WAIT_FOR_CAR_ASSIGN: "🙋",
        config.TripState.CAR_ASSIGNED: "🚕",
        config.TripState.NO_CARS: "❌",
    }.get(state, "•")


def trip_state_label(state: int, language: int) -> str:
    return {
        config.TripState.WAIT_FOR_CAR_ASSIGN: i18n.msg("TRIP_STATUS_WAIT_FOR_CAR_ASSIGN", language),
        config.TripState.CAR_ASSIGNED: i18n.msg("TRIP_STATUS_CAR_ASSIGNED", language),
        config.TripState.NO_CARS: i18n.msg("TRIP_STATUS_NO_CARS", language),
    }.get(state, i18n.msg("TRIP_STATUS_UNKNOWN", language))


def order_state_filter_label(state_filter: int, language: int) -> str:
    return {
        100: i18n.btn("order_filter_state_all", language),
        config.TripState.WAIT_FOR_CAR_ASSIGN: i18n.btn("order_filter_state_active", language),
        config.TripState.CAR_ASSIGNED: i18n.btn("order_filter_state_assigned", language),
        config.TripState.NO_CARS: i18n.btn("order_filter_state_no_cars", language),
    }.get(state_filter, i18n.btn("order_filter_state_all", language))


def order_class_filter_label(class_filter: str, language: int) -> str:
    resolved_class = config.resolve_taxi_class(class_filter)
    if class_filter == resolved_class.value:
        return i18n.msg(
            "ORDER_FILTER_CLASS",
            language,
            taxi_class=taxi_class_label(class_filter, language),
        )
    return i18n.btn("order_filter_class_all", language)


def next_order_state_filter(state_filter: int) -> int:
    cycle = [
        100,
        config.TripState.WAIT_FOR_CAR_ASSIGN,
        config.TripState.CAR_ASSIGNED,
        config.TripState.NO_CARS,
    ]
    try:
        idx = cycle.index(state_filter)
    except ValueError:
        return cycle[0]
    return cycle[(idx + 1) % len(cycle)]


def next_order_class_filter(class_filter: str) -> str:
    cycle = ["all", config.TaxiClass.ECONOM.value, config.TaxiClass.COMFORT.value]
    if class_filter not in cycle:
        return cycle[0]
    idx = cycle.index(class_filter)
    return cycle[(idx + 1) % len(cycle)]


def taxi_class_kb(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("econom_class", language)))
    builder.add(KeyboardButton(text=i18n.btn("comfort_class", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def client_main_menu(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("add_trip", language)))
    builder.add(KeyboardButton(text=i18n.btn("settings", language)))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def back(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    return builder.as_markup(resize_keyboard=True)


def yes_or_no_kb(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("yes", language)))
    builder.add(KeyboardButton(text=i18n.btn("no", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def skip_kb(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("skip", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def admin_main_menu(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("routes_menu", language)))
    builder.add(KeyboardButton(text=i18n.btn("cars_menu", language)))
    builder.add(KeyboardButton(text=i18n.btn("orders", language)))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def route_menu(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("add_route", language)))
    builder.add(KeyboardButton(text=i18n.btn("delete_route", language)))
    builder.add(KeyboardButton(text=i18n.btn("edit_route", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 1, 1)
    return builder.as_markup(resize_keyboard=True)


def cars_menu(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("add_car", language)))
    builder.add(KeyboardButton(text=i18n.btn("delete_car", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def delete_cars_kb(cars_info: list[str], language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for car in cars_info:
        builder.add(KeyboardButton(text=car))
    builder.adjust(2)
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    return builder.as_markup(resize_keyboard=True)


def choice_routes_kb(routes: list[str], language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for route in routes:
        builder.add(KeyboardButton(text=route))
    builder.adjust(1)
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    return builder.as_markup(resize_keyboard=True)


def edit_route_price(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("edit_day_time_price", language)))
    builder.add(KeyboardButton(text=i18n.btn("edit_night_time_price", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def orders_carousel(
    trips: Iterable[Trip],
    *,
    state_filter: int,
    class_filter: str,
    language: int,
) -> InlineKeyboardMarkup:
    trip_list = list(trips)
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text=order_state_filter_label(state_filter, language),
            callback_data=f"orders_{next_order_state_filter(state_filter)}_{class_filter}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text=order_class_filter_label(class_filter, language),
            callback_data=f"orders_{state_filter}_{next_order_class_filter(class_filter)}",
        )
    )

    for trip in trip_list:
        builder.add(
            InlineKeyboardButton(
                text=(
                    f"{trip_state_icon(trip.state)} "
                    f"Заказ №{trip.id} [{taxi_class_short_label(trip.taxi_class)}]"
                ),
                callback_data=f"order_{trip.id}_{state_filter}_{class_filter}",
            )
        )

    builder.adjust(2, *([1] * len(trip_list)))
    return builder.as_markup()


def choose_car_for_trip(
    trip_id: int,
    cars: list,
    language: int,
    *,
    state_filter: int,
    class_filter: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for car in cars:
        builder.add(
            InlineKeyboardButton(
                text=f"{taxi_class_label(car.taxi_class, language)} · {car.car_info}",
                callback_data=f"choose_{trip_id}_{car.id}_{state_filter}_{class_filter}",
            )
        )

    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("refresh_order_card", language),
            callback_data=f"order_{trip_id}_{state_filter}_{class_filter}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("mark_no_free_cars", language),
            callback_data=f"no_cars_{trip_id}_{state_filter}_{class_filter}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("back", language),
            callback_data=f"back_to_orders_{state_filter}_{class_filter}",
        )
    )
    builder.adjust(1)
    return builder.as_markup()


def cancel_car_assign(
    trip_id: int,
    language: int,
    *,
    state_filter: int,
    class_filter: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("cancel_car_assign", language),
            callback_data=f"cancel_car_assign_{trip_id}_{state_filter}_{class_filter}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("refresh_order_card", language),
            callback_data=f"order_{trip_id}_{state_filter}_{class_filter}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("back", language),
            callback_data=f"back_to_orders_{state_filter}_{class_filter}",
        )
    )
    builder.adjust(1)
    return builder.as_markup()


def back_to_order(language: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text=i18n.btn("back", language),
            callback_data="back_to_orders",
        )
    )
    return builder.as_markup()


def settings_menu(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("edit_phone_number", language)))
    builder.add(KeyboardButton(text=i18n.btn("change_language", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def languages(language: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("rus_language", language)))
    builder.add(KeyboardButton(text=i18n.btn("tatar_language", language)))
    builder.add(KeyboardButton(text=i18n.btn("eng_language", language)))
    builder.add(KeyboardButton(text=i18n.btn("chinese_language", language)))
    builder.add(KeyboardButton(text=i18n.btn("back", language)))
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def registration_choose_language() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=i18n.btn("rus_language", config.Languages.RUS)))
    builder.add(KeyboardButton(text=i18n.btn("tatar_language", config.Languages.RUS)))
    builder.add(KeyboardButton(text=i18n.btn("eng_language", config.Languages.RUS)))
    builder.add(KeyboardButton(text=i18n.btn("chinese_language", config.Languages.RUS)))
    builder.adjust(2, 2)
    return builder.as_markup(resize_keyboard=True)
