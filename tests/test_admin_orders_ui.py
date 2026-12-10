# ruff: noqa: E402

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import Languages, TaxiClass, TripState
from keyboards.keyboards import choose_car_for_trip, orders_carousel, trip_state_label


class AdminOrdersUiTests(unittest.TestCase):
    def test_orders_carousel_shows_state_and_class_in_button_text(self) -> None:
        trips = [
            SimpleNamespace(id=42, state=TripState.CAR_ASSIGNED, taxi_class=TaxiClass.COMFORT.value)
        ]
        keyboard = orders_carousel(
            trips,
            state_filter=100,
            class_filter="all",
            language=Languages.RUS,
        )
        filter_row = keyboard.inline_keyboard[0]
        order_button = keyboard.inline_keyboard[1][0]

        self.assertEqual(2, len(filter_row))
        self.assertIn("Статус:", filter_row[0].text)
        self.assertIn("Класс:", filter_row[1].text)
        self.assertIn("🚕", order_button.text)
        self.assertIn("[К]", order_button.text)
        self.assertEqual("order_42_100_all", order_button.callback_data)

    def test_choose_car_for_trip_shows_class_and_car_info(self) -> None:
        cars = [SimpleNamespace(id=1, car_info="Kia Rio", taxi_class=TaxiClass.COMFORT.value)]
        keyboard = choose_car_for_trip(
            7,
            cars,
            Languages.RUS,
            state_filter=100,
            class_filter="all",
        )
        first_car_button = keyboard.inline_keyboard[0][0]
        refresh_button = keyboard.inline_keyboard[1][0]

        self.assertIn("Комфорт", first_car_button.text)
        self.assertIn("Kia Rio", first_car_button.text)
        self.assertEqual("Обновить карточку", refresh_button.text)
        self.assertEqual("choose_7_1_100_all", first_car_button.callback_data)
        self.assertEqual("order_7_100_all", refresh_button.callback_data)

    def test_trip_state_label_returns_human_readable_value(self) -> None:
        self.assertEqual(
            "Машина назначена",
            trip_state_label(TripState.CAR_ASSIGNED, Languages.RUS),
        )

    def test_trip_state_label_is_localized(self) -> None:
        self.assertEqual(
            "Car assigned",
            trip_state_label(TripState.CAR_ASSIGNED, Languages.ENG),
        )

    def test_orders_filter_labels_are_localized(self) -> None:
        keyboard = orders_carousel(
            [],
            state_filter=100,
            class_filter="all",
            language=Languages.ENG,
        )
        filter_row = keyboard.inline_keyboard[0]
        self.assertIn("Status:", filter_row[0].text)
        self.assertIn("Class:", filter_row[1].text)
