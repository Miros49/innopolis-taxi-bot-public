# ruff: noqa: E402

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from services import bootstrap


class BootstrapPathTests(unittest.TestCase):
    def test_data_dir_points_to_repo_data_folder(self) -> None:
        expected = (ROOT_DIR / "data").resolve()
        self.assertEqual(bootstrap.DATA_DIR.resolve(), expected)
        self.assertTrue(bootstrap.DATA_DIR.exists())
