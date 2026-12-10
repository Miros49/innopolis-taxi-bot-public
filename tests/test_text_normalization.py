# ruff: noqa: E402

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from services.validation import normalize_text


class TextNormalizationTests(unittest.TestCase):
    def test_normalize_text_handles_none(self) -> None:
        self.assertIsNone(normalize_text(None))

    def test_normalize_text_strips_whitespace(self) -> None:
        self.assertEqual(normalize_text("  abc  "), "abc")

    def test_normalize_text_returns_none_for_blank(self) -> None:
        self.assertIsNone(normalize_text("   "))
