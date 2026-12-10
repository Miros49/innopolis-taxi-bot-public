# ruff: noqa: E402

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import i18n
from config import Languages, TaxiClass
from handlers.client.create_trip import (
    choose_taxi_class,
    confirm_alternative_taxi_class,
    continue_with_price,
    send_additional_info,
    send_arrival_point,
    send_date,
    send_departure_point,
    send_time,
)
from states import ClientStates


class DummyState:
    def __init__(self, data: dict | None = None) -> None:
        self._data = data or {}
        self.state = None

    async def set_state(self, state) -> None:
        self.state = state

    async def update_data(self, **kwargs) -> None:
        self._data.update(kwargs)

    async def get_data(self) -> dict:
        return dict(self._data)


class DummyMessage:
    def __init__(self, *, text: str | None, user_id: int = 123) -> None:
        self.text = text
        self.from_user = SimpleNamespace(id=user_id)
        self.answer = AsyncMock()
        self.bot = SimpleNamespace(send_message=AsyncMock())


class CreateTripHandlerTests(unittest.IsolatedAsyncioTestCase):
    async def test_full_trip_creation_flow_persists_selected_taxi_class(self) -> None:
        with (
            patch(
                "handlers.client.create_trip.repositories.get_client_language",
                new_callable=AsyncMock,
            ) as get_client_language,
            patch(
                "handlers.client.create_trip.find_route",
                new_callable=AsyncMock,
            ) as find_route,
            patch(
                "handlers.client.create_trip.get_price_for_trip",
            ) as get_price_for_trip,
            patch(
                "handlers.client.create_trip.repositories.get_cars",
                new_callable=AsyncMock,
            ) as get_cars,
            patch(
                "handlers.client.create_trip.repositories.get_client",
                new_callable=AsyncMock,
            ) as get_client,
            patch(
                "handlers.client.create_trip.repositories.create_trip",
                new_callable=AsyncMock,
            ) as create_trip,
            patch(
                "handlers.client.create_trip.settings",
                new=SimpleNamespace(admin_ids=[]),
            ),
        ):
            get_client_language.return_value = Languages.RUS
            find_route.return_value = SimpleNamespace(id=1)
            get_price_for_trip.return_value = 777
            get_cars.return_value = [SimpleNamespace(id=10, taxi_class=TaxiClass.COMFORT.value)]
            get_client.return_value = SimpleNamespace(phone_number="+79001234567")
            create_trip.return_value = SimpleNamespace(id=55)

            state = DummyState()
            message = DummyMessage(text="Иннополис")

            await send_departure_point(message, state, session=object())
            message.text = "Казань"
            await send_arrival_point(message, state, session=object())
            message.text = "2026-02-24"
            await send_date(message, state, session=object())
            message.text = "09:30"
            await send_time(message, state, session=object())
            message.text = i18n.btn("comfort_class", Languages.RUS)
            await choose_taxi_class(message, state, session=object())
            message.text = i18n.btn("yes", Languages.RUS)
            await continue_with_price(message, state, session=object())
            message.text = i18n.btn("skip", Languages.RUS)
            await send_additional_info(message, state, session=object())

            create_trip.assert_awaited_once_with(
                unittest.mock.ANY,
                departure_point="Иннополис",
                arrival_point="Казань",
                time="09:30",
                additional_info=None,
                client_id=123,
                price=777,
                phone_number="+79001234567",
                trip_date="2026-02-24",
                taxi_class=TaxiClass.COMFORT.value,
            )
            self.assertEqual(state.state, ClientStates.main_menu)

    async def test_send_departure_point_rejects_non_text(self) -> None:
        with patch(
            "handlers.client.create_trip.repositories.get_client_language",
            new_callable=AsyncMock,
        ) as get_client_language:
            get_client_language.return_value = Languages.RUS

            state = DummyState()
            message = DummyMessage(text=None)

            await send_departure_point(message, state, session=object())

            message.answer.assert_awaited_once()
            self.assertEqual(
                message.answer.await_args.kwargs["text"],
                i18n.msg("SEND_DEPARTURE_POINT", Languages.RUS),
            )
            self.assertEqual(state._data, {})
            self.assertIsNone(state.state)

    async def test_send_departure_point_normalizes_whitespace(self) -> None:
        with patch(
            "handlers.client.create_trip.repositories.get_client_language",
            new_callable=AsyncMock,
        ) as get_client_language:
            get_client_language.return_value = Languages.RUS

            state = DummyState()
            message = DummyMessage(text="   Innopolis   ")

            await send_departure_point(message, state, session=object())

            self.assertEqual(state._data.get("departure_point"), "Innopolis")
            self.assertEqual(state.state, ClientStates.send_arrival_point)
            message.answer.assert_awaited_once()

    async def test_send_additional_info_restarts_if_required_data_is_missing(self) -> None:
        with (
            patch(
                "handlers.client.create_trip.repositories.get_client_language",
                new_callable=AsyncMock,
            ) as get_client_language,
            patch(
                "handlers.client.create_trip.repositories.get_client",
                new_callable=AsyncMock,
            ) as get_client,
            patch(
                "handlers.client.create_trip.repositories.create_trip",
                new_callable=AsyncMock,
            ) as create_trip,
        ):
            get_client_language.return_value = Languages.RUS

            state = DummyState(
                data={
                    "departure_point": "Innopolis",
                    "arrival_point": "Kazan",
                    "date": "",
                    "time": "12:30",
                }
            )
            message = DummyMessage(text="Доп. информация")

            await send_additional_info(message, state, session=object())

            get_client.assert_not_awaited()
            create_trip.assert_not_awaited()
            self.assertEqual(state.state, ClientStates.send_departure_point)
            self.assertEqual(
                message.answer.await_args.kwargs["text"],
                i18n.msg("SEND_DEPARTURE_POINT", Languages.RUS),
            )

    async def test_choose_taxi_class_offers_alternative_when_selected_unavailable(self) -> None:
        with (
            patch(
                "handlers.client.create_trip.repositories.get_client_language",
                new_callable=AsyncMock,
            ) as get_client_language,
            patch(
                "handlers.client.create_trip.repositories.get_cars",
                new_callable=AsyncMock,
            ) as get_cars,
        ):
            get_client_language.return_value = Languages.RUS
            get_cars.side_effect = [[], [SimpleNamespace(id=1)]]

            state = DummyState(data={"time": "12:30"})
            message = DummyMessage(text=i18n.btn("comfort_class", Languages.RUS))

            await choose_taxi_class(message, state, session=object())

            self.assertEqual(state.state, ClientStates.confirm_alternative_taxi_class)
            self.assertEqual(state._data.get("requested_taxi_class"), "comfort")
            self.assertEqual(state._data.get("alternative_taxi_class"), "econom")
            self.assertIn(
                i18n.btn("econom_class", Languages.RUS),
                message.answer.await_args.kwargs["text"],
            )

    async def test_choose_taxi_class_back_returns_to_send_time(self) -> None:
        with patch(
            "handlers.client.create_trip.repositories.get_client_language",
            new_callable=AsyncMock,
        ) as get_client_language:
            get_client_language.return_value = Languages.RUS

            state = DummyState()
            message = DummyMessage(text=i18n.btn("back", Languages.RUS))

            await choose_taxi_class(message, state, session=object())

            self.assertEqual(state.state, ClientStates.send_time)
            self.assertEqual(
                message.answer.await_args.kwargs["text"],
                i18n.msg("SEND_TIME", Languages.RUS),
            )

    async def test_choose_taxi_class_uses_selected_class_when_available(self) -> None:
        with (
            patch(
                "handlers.client.create_trip.repositories.get_client_language",
                new_callable=AsyncMock,
            ) as get_client_language,
            patch(
                "handlers.client.create_trip.repositories.get_cars",
                new_callable=AsyncMock,
            ) as get_cars,
            patch(
                "handlers.client.create_trip._continue_with_selected_taxi_class",
                new_callable=AsyncMock,
            ) as continue_with_selected_class,
        ):
            get_client_language.return_value = Languages.RUS
            get_cars.return_value = [SimpleNamespace(id=2)]

            state = DummyState(data={"time": "10:00"})
            message = DummyMessage(text=i18n.btn("econom_class", Languages.RUS))

            await choose_taxi_class(message, state, session=object())

            continue_with_selected_class.assert_awaited_once()
            self.assertEqual(
                continue_with_selected_class.await_args.args[4],
                TaxiClass.ECONOM,
            )

    async def test_confirm_alternative_yes_uses_alternative_class(self) -> None:
        with (
            patch(
                "handlers.client.create_trip.repositories.get_client_language",
                new_callable=AsyncMock,
            ) as get_client_language,
            patch(
                "handlers.client.create_trip._continue_with_selected_taxi_class",
                new_callable=AsyncMock,
            ) as continue_with_selected_class,
        ):
            get_client_language.return_value = Languages.RUS

            state = DummyState(
                data={"requested_taxi_class": "comfort", "alternative_taxi_class": "econom"}
            )
            message = DummyMessage(text=i18n.btn("yes", Languages.RUS))

            await confirm_alternative_taxi_class(message, state, session=object())

            continue_with_selected_class.assert_awaited_once()
            self.assertEqual(
                continue_with_selected_class.await_args.args[4],
                TaxiClass.ECONOM,
            )

    async def test_confirm_alternative_no_keeps_requested_class(self) -> None:
        with (
            patch(
                "handlers.client.create_trip.repositories.get_client_language",
                new_callable=AsyncMock,
            ) as get_client_language,
            patch(
                "handlers.client.create_trip._continue_with_selected_taxi_class",
                new_callable=AsyncMock,
            ) as continue_with_selected_class,
        ):
            get_client_language.return_value = Languages.RUS

            state = DummyState(
                data={"requested_taxi_class": "comfort", "alternative_taxi_class": "econom"}
            )
            message = DummyMessage(text=i18n.btn("no", Languages.RUS))

            await confirm_alternative_taxi_class(message, state, session=object())

            continue_with_selected_class.assert_awaited_once()
            self.assertEqual(
                continue_with_selected_class.await_args.args[4],
                TaxiClass.COMFORT,
            )

    async def test_confirm_alternative_back_returns_to_choose_class(self) -> None:
        with patch(
            "handlers.client.create_trip.repositories.get_client_language",
            new_callable=AsyncMock,
        ) as get_client_language:
            get_client_language.return_value = Languages.RUS

            state = DummyState(
                data={"requested_taxi_class": "comfort", "alternative_taxi_class": "econom"}
            )
            message = DummyMessage(text=i18n.btn("back", Languages.RUS))

            await confirm_alternative_taxi_class(message, state, session=object())

            self.assertEqual(state.state, ClientStates.choose_taxi_class)
            self.assertEqual(
                message.answer.await_args.kwargs["text"],
                i18n.msg("CHOOSE_TAXI_CLASS", Languages.RUS),
            )
