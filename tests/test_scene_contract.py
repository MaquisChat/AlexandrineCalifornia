"""Tests for costly coordinate, provenance and import failures."""
import copy
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from scene_contract import SceneError, footprint_corners, load_scene, unreal_position, validate_scene


class SceneContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = load_scene(ROOT / "data/highland_stage0.json", ROOT / "research/sources.csv")

    def test_scene_cannot_claim_measured_geometry(self):
        self.assertTrue(all(p["geometry_status"] == "invented_placeholder" for p in self.seed["primitives"]))
        self.assertIn("synthetic", self.seed["coordinate_system"]["elevation_status"])

    def test_metre_centimetre_and_handedness_conversion(self):
        self.assertEqual(unreal_position([10, 2, .85]), [1000, -200, 85])
        self.assertEqual(unreal_position([0, -50, 0]), [0, 5000, 0])

    def test_rotated_footprint_has_independent_expected_corners(self):
        square = {"center_m": [10, 20, 0], "size_m": [4, 2, 1], "rotation_deg": 90}
        expected = [(11,18),(11,22),(9,22),(9,18),(11,18)]
        for actual, target in zip(footprint_corners(square), expected):
            for a, t in zip(actual, target): self.assertAlmostEqual(a, t)

    def test_duplicate_feature_rejected(self):
        s = copy.deepcopy(self.seed); s["primitives"].append(s["primitives"][0])
        with self.assertRaisesRegex(SceneError, "duplicate"): validate_scene(s)

    def test_invalid_dimension_rejected(self):
        for v in [0, -5, float("nan"), float("inf"), True]:
            s = copy.deepcopy(self.seed); s["primitives"][0]["size_m"][0] = v
            with self.subTest(v=v), self.assertRaises(SceneError): validate_scene(s)

    def test_spawn_off_road_rejected(self):
        s = copy.deepcopy(self.seed); s["spawn"]["position_m"] = [160, 80, .85]
        with self.assertRaisesRegex(SceneError, "not over a road"): validate_scene(s)

    def test_wrong_units_rejected(self):
        s = copy.deepcopy(self.seed); s["coordinate_system"]["units"] = "feet"
        with self.assertRaises(SceneError): validate_scene(s)

    def test_unknown_source_rejected(self):
        s = copy.deepcopy(self.seed); s["primitives"][0]["source_ids"] = ["NOT_A_SOURCE"]
        with self.assertRaisesRegex(SceneError, "unknown source"): validate_scene(s, {"H01", "H03"})

    def test_documented_geometry_needs_provenance(self):
        s = copy.deepcopy(self.seed); s["primitives"][0]["geometry_status"] = "documented"
        with self.assertRaisesRegex(SceneError, "needs supporting sources"): validate_scene(s)

    def test_malformed_records_fail_before_import(self):
        for field in ["name", "notes"]:
            s = copy.deepcopy(self.seed); del s["primitives"][0][field]
            with self.subTest(field=field), self.assertRaises(SceneError): validate_scene(s)
        for field in ["coordinate_system", "spawn"]:
            s = copy.deepcopy(self.seed); s[field] = []
            with self.subTest(field=field), self.assertRaises(SceneError): validate_scene(s)
        s = copy.deepcopy(self.seed); s["schema_version"] = True
        with self.assertRaises(SceneError): validate_scene(s)


if __name__ == "__main__": unittest.main()
