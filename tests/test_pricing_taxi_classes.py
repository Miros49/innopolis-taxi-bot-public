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

from config import TaxiClass
from services.pricing import get_price_for_trip


class PricingTaxiClassTests(unittest.TestCase):
    def test_econom_uses_base_price(self) -> None:
        route = SimpleNamespace(price_during_the_day=100, price_during_the_night=150)
        self.assertEqual(get_price_for_trip(route, "10:00", TaxiClass.ECONOM), 100)

    def test_comfort_applies_multiplier_and_rounds_up(self) -> None:
        route = SimpleNamespace(price_during_the_day=101, price_during_the_night=100)
        self.assertEqual(get_price_for_trip(route, "12:00", TaxiClass.COMFORT), 127)

    def test_unknown_class_falls_back_to_econom(self) -> None:
        route = SimpleNamespace(price_during_the_day=100, price_during_the_night=120)
        self.assertEqual(get_price_for_trip(route, "22:30", "unknown"), 120)

