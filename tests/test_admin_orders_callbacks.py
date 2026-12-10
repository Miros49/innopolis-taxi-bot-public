# ruff: noqa: E402

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from aiogram.exceptions import TelegramForbiddenError

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import TripState
from handlers.admin.orders_menu import choice_order, choose_car, edit_orders_filter


class DummyCallbackMessage:
    def __init__(self) -> None:
        self.edit_text = AsyncMock()


class DummyCallbackQuery:
    def __init__(self, *, user_id: int, data: str) -> None:
        self.from_user = SimpleNamespace(id=user_id)
        self.data = data
        self.message = DummyCallbackMessage()
        self.answer = AsyncMock()
        self.bot = SimpleNamespace(send_message=AsyncMock())


class OrdersCallbacksTests(unittest.IsolatedAsyncioTestCase):
    async def test_edit_orders_filter_ignores_invalid_payload_shape(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="orders_bad")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trips_filtered",
                new_callable=AsyncMock,
            ) as get_trips_filtered,
        ):
            await edit_orders_filter(query, session=object())

            get_trips_filtered.assert_not_awaited()
            query.message.edit_text.assert_not_awaited()

    async def test_edit_orders_filter_ignores_unsupported_filter_value(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="orders_999_all")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trips_filtered",
                new_callable=AsyncMock,
            ) as get_trips_filtered,
        ):
            await edit_orders_filter(query, session=object())

            get_trips_filtered.assert_not_awaited()
            query.message.edit_text.assert_not_awaited()

    async def test_edit_orders_filter_applies_state_and_class(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="orders_100_comfort")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trips_filtered",
                new_callable=AsyncMock,
            ) as get_trips_filtered,
            patch(
                "handlers.admin.orders_menu.keyboards.orders_carousel",
            ) as orders_carousel,
        ):
            get_trips_filtered.return_value = []
            orders_carousel.return_value = "kb"

            await edit_orders_filter(query, session=object())

            get_trips_filtered.assert_awaited_once_with(
                unittest.mock.ANY,
                state=None,
                taxi_class="comfort",
            )
            orders_carousel.assert_called_once_with(
                trips=[],
                state_filter=100,
                class_filter="comfort",
                language=unittest.mock.ANY,
            )
            query.message.edit_text.assert_awaited_once()

    async def test_choice_order_renders_readable_status_and_class(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="order_10")
        query.bot = None

        trip = SimpleNamespace(
            id=10,
            departure_point="Точка А",
            arrival_point="Точка Б",
            date="2026-02-23",
            time="09:30",
            additional_info=None,
            price=550,
            phone_number="+79000000000",
            taxi_class="comfort",
            state=TripState.CAR_ASSIGNED,
            car=SimpleNamespace(car_info="Kia Rio"),
            client_id=100500,
        )

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trip",
                new_callable=AsyncMock,
            ) as get_trip,
            patch(
                "handlers.admin.orders_menu.keyboards.cancel_car_assign",
            ) as cancel_car_assign,
        ):
            get_trip.return_value = trip
            cancel_car_assign.return_value = "kb"

            await choice_order(query, session=object())

            query.message.edit_text.assert_awaited_once()
            cancel_car_assign.assert_called_once_with(
                trip_id=10,
                language=unittest.mock.ANY,
                state_filter=100,
                class_filter="all",
            )
            kwargs = query.message.edit_text.await_args.kwargs
            self.assertIn("Заказ №10", kwargs["text"])
            self.assertIn("Статус: Машина назначена", kwargs["text"])
            self.assertIn("Класс: 🔵 Комфорт", kwargs["text"])

    async def test_choose_car_ignores_invalid_callback_payload(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="choose_not_enough_parts")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trip",
                new_callable=AsyncMock,
            ) as get_trip,
            patch(
                "handlers.admin.orders_menu.repositories.get_car",
                new_callable=AsyncMock,
            ) as get_car,
            patch(
                "handlers.admin.orders_menu.repositories.update_trip",
                new_callable=AsyncMock,
            ) as update_trip,
        ):
            await choose_car(query, session=object())

            get_trip.assert_not_awaited()
            get_car.assert_not_awaited()
            update_trip.assert_not_awaited()
            query.answer.assert_not_awaited()
            query.message.edit_text.assert_not_awaited()

    async def test_choose_car_ignores_non_numeric_payload_parts(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="choose_trip_car")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trip",
                new_callable=AsyncMock,
            ) as get_trip,
            patch(
                "handlers.admin.orders_menu.repositories.get_car",
                new_callable=AsyncMock,
            ) as get_car,
            patch(
                "handlers.admin.orders_menu.repositories.update_trip",
                new_callable=AsyncMock,
            ) as update_trip,
        ):
            await choose_car(query, session=object())

            get_trip.assert_not_awaited()
            get_car.assert_not_awaited()
            update_trip.assert_not_awaited()
            query.answer.assert_not_awaited()
            query.message.edit_text.assert_not_awaited()

    async def test_choose_car_continues_when_client_notifications_forbidden(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="choose_10_20")
        query.bot.send_message.side_effect = TelegramForbiddenError(None, "forbidden")

        trip = SimpleNamespace(id=10, client_id=100500)
        car = SimpleNamespace(id=20, car_info="Kia Rio")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trip",
                new_callable=AsyncMock,
            ) as get_trip,
            patch(
                "handlers.admin.orders_menu.repositories.get_car",
                new_callable=AsyncMock,
            ) as get_car,
            patch(
                "handlers.admin.orders_menu.repositories.update_trip",
                new_callable=AsyncMock,
            ) as update_trip,
            patch(
                "handlers.admin.orders_menu.repositories.get_trips_filtered",
                new_callable=AsyncMock,
            ) as get_trips_filtered,
        ):
            get_trip.return_value = trip
            get_car.return_value = car
            get_trips_filtered.return_value = []

            await choose_car(query, session=object())

            update_trip.assert_awaited_once_with(
                unittest.mock.ANY,
                10,
                car_id=20,
                state=unittest.mock.ANY,
            )
            query.answer.assert_awaited_once()
            query.message.edit_text.assert_awaited_once()

    async def test_choose_car_preserves_filter_context(self) -> None:
        query = DummyCallbackQuery(user_id=7, data="choose_10_20_2_comfort")
        query.bot.send_message.side_effect = TelegramForbiddenError(None, "forbidden")
        trip = SimpleNamespace(id=10, client_id=100500)
        car = SimpleNamespace(id=20, car_info="Kia Rio")

        with (
            patch(
                "handlers.admin.orders_menu.settings",
                new=SimpleNamespace(admin_ids=[7]),
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trip",
                new_callable=AsyncMock,
            ) as get_trip,
            patch(
                "handlers.admin.orders_menu.repositories.get_car",
                new_callable=AsyncMock,
            ) as get_car,
            patch(
                "handlers.admin.orders_menu.repositories.update_trip",
                new_callable=AsyncMock,
            ),
            patch(
                "handlers.admin.orders_menu.repositories.get_trips_filtered",
                new_callable=AsyncMock,
            ) as get_trips_filtered,
        ):
            get_trip.return_value = trip
            get_car.return_value = car
            get_trips_filtered.return_value = []

            await choose_car(query, session=object())

            get_trips_filtered.assert_awaited_once_with(
                unittest.mock.ANY,
                state=2,
                taxi_class="comfort",
            )
