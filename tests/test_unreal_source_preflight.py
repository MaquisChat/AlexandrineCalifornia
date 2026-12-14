"""Offline checks for new Unreal first-playable automation."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_unreal_source import check_source


class TestUnrealSourcePreflight(unittest.TestCase):
    def test_consistent_source(self):
        report = check_source()
        self.assertGreater(report["stage0_primitives"], 0)
        self.assertFalse(report["gameplay_tested"])

    def test_reject_stale_staged_data(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "data").mkdir()
            (root / "unreal/Content/Prototype").mkdir(parents=True)
            (root / "data/highland_stage0.json").write_text('{"schema_version": 1}')
            (root / "unreal/Content/Prototype/highland_stage0.json").write_text('{}')
            with self.assertRaisesRegex(RuntimeError, "diverges"):
                check_source(root)
