"""Tests for provenance, source-frame confusion, unsafe replacement and rollback."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from sanborn_scene_contract import ReviewError, inside, load_patch, validate_patch


class SanbornReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "data/highland_stage0.json").read_bytes()
        cls.base = json.loads(cls.raw)
        cls.digest = hashlib.sha256(cls.raw).hexdigest()
        cls.seed = {
            "review_schema_version": 1, "scene_id": "test_only", "target_date": "1939-01",
            "base_scene_sha256": cls.digest,
            "coordinate_system": cls.base["coordinate_system"],
            "notes": "Synthetic test fixture; these coordinates are not historical evidence.",
            "remove_feature_ids": ["mass_n02"],
            "features": [{
                "id": "test_footprint", "name": "Synthetic test shape", "kind": "mass",
                "footprint_local_m": [[50, 20], [70, 20], [70, 30], [60, 30], [60, 40], [50, 40], [50, 20]],
                "base_z_m": 0, "height_m": 6, "xy_status": "map_derived_provisional",
                "z_status": "invented_placeholder", "target_date_status": "inferred_for_1939",
                "source_ids": ["H01"], "map_states": ["test_fixture"],
                "transform_id": "test_fixture", "uncertainty_m": 5,
                "notes": "Fixture only, not a proposed historical measurement.",
                "color_rgb": [.7, .5, .3], "collision": True, "comparison_only": False,
            }],
        }

    def test_valid_concave_ring_and_point_in_polygon(self):
        patch = copy.deepcopy(self.seed)
        validate_patch(self.base, self.digest, patch, {"H01"})
        ring = patch["features"][0]["footprint_local_m"]
        self.assertTrue(inside([55, 35], ring))
        self.assertFalse(inside([65, 35], ring))

    def test_revision_guard_rejects_different_base(self):
        with self.assertRaisesRegex(ReviewError, "checksum mismatch"):
            validate_patch(self.base, "0" * 64, self.seed)

    def test_rejects_geographic_or_projected_coordinates_in_local_frame(self):
        patch = copy.deepcopy(self.seed)
        patch["coordinate_system"]["units"] = "feet"
        with self.assertRaisesRegex(ReviewError, "frame and origin"):
            validate_patch(self.base, self.digest, patch)
        patch = copy.deepcopy(self.seed)
        patch["features"][0]["footprint_local_m"] = [[376000, 3775000], [376020, 3775000], [376020, 3775010], [376000, 3775000]]
        with self.assertRaisesRegex(ReviewError, "outside review bounds"):
            validate_patch(self.base, self.digest, patch)

    def test_rejects_1939_and_height_overclaim(self):
        for field in ["target_date_status", "z_status", "xy_status"]:
            patch = copy.deepcopy(self.seed)
            patch["features"][0][field] = "documented"
            with self.subTest(field=field), self.assertRaises(ReviewError):
                validate_patch(self.base, self.digest, patch)

    def test_later_only_footprint_cannot_leak_into_candidate(self):
        patch = copy.deepcopy(self.seed)
        patch["features"][0]["target_date_status"] = "not_asserted_for_1939"
        with self.assertRaisesRegex(ReviewError, "comparison_only"):
            validate_patch(self.base, self.digest, patch)
        patch["features"][0]["comparison_only"] = True
        with self.assertRaisesRegex(ReviewError, "cannot request collision"):
            validate_patch(self.base, self.digest, patch)

    def test_source_and_transform_are_required_for_map_claim(self):
        for field, value in [("source_ids", []), ("map_states", []), ("transform_id", "provisional_layout")]:
            patch = copy.deepcopy(self.seed)
            patch["features"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ReviewError, "map-derived XY needs"):
                validate_patch(self.base, self.digest, patch)

    def test_rejects_unknown_source_or_missing_uncertainty(self):
        patch = copy.deepcopy(self.seed)
        patch["features"][0]["source_ids"] = ["not_real"]
        with self.assertRaisesRegex(ReviewError, "unknown source"):
            validate_patch(self.base, self.digest, patch, {"H01"})
        for value in [0, -1, None, float("nan"), True]:
            patch = copy.deepcopy(self.seed)
            patch["features"][0]["uncertainty_m"] = value
            with self.subTest(value=value), self.assertRaises(ReviewError):
                validate_patch(self.base, self.digest, patch)

    def test_bad_polygon_and_duplicate_ids_rejected(self):
        patch = copy.deepcopy(self.seed)
        patch["features"][0]["footprint_local_m"] = [[0, 0], [10, 10], [0, 10], [10, 0], [0, 0]]
        with self.assertRaises(ReviewError):
            validate_patch(self.base, self.digest, patch)
        patch = copy.deepcopy(self.seed)
        patch["features"].append(copy.deepcopy(patch["features"][0]))
        with self.assertRaisesRegex(ReviewError, "duplicate feature"):
            validate_patch(self.base, self.digest, patch)

    def test_removing_spawn_road_requires_replacement_under_spawn(self):
        patch = copy.deepcopy(self.seed)
        patch["remove_feature_ids"] += ["road_highland", "road_hollywood_w", "road_hollywood_e"]
        with self.assertRaisesRegex(ReviewError, "no collidable candidate road"):
            validate_patch(self.base, self.digest, patch)
        replacement = copy.deepcopy(patch["features"][0])
        replacement.update({
            "id": "replacement_road", "kind": "road", "base_z_m": -.2, "height_m": .2,
            "footprint_local_m": [[-60, -12], [100, -12], [100, 12], [-60, 12], [-60, -12]],
        })
        patch["features"].append(replacement)
        validate_patch(self.base, self.digest, patch)

    def test_loading_and_failed_review_do_not_change_base_or_patch(self):
        with tempfile.TemporaryDirectory() as directory:
            base_path, patch_path = Path(directory) / "base.json", Path(directory) / "patch.json"
            base_path.write_bytes(self.raw)
            raw_patch = json.dumps(self.seed).encode()
            patch_path.write_bytes(raw_patch)
            load_patch(base_path, patch_path)
            self.assertEqual(base_path.read_bytes(), self.raw)
            self.assertEqual(patch_path.read_bytes(), raw_patch)
            changed = copy.deepcopy(self.seed)
            changed["base_scene_sha256"] = "0" * 64
            patch_path.write_text(json.dumps(changed))
            with self.assertRaises(ReviewError):
                load_patch(base_path, patch_path)
            self.assertEqual(base_path.read_bytes(), self.raw)

    def test_provisional_cutoff_cannot_lose_its_geometry_qualification(self):
        patch = copy.deepcopy(self.seed)
        item = patch["features"][0]
        item.update({
            "xy_status": "inferred", "geometry_semantics": "Synthetic component cutoff fixture.",
            "boundary_note": "This edge is a review cutoff, not an authenticated building wall.",
            "provisional_cutoff_segments": [[0, 1]],
        })
        validate_patch(self.base, self.digest, patch)
        item["provisional_cutoff_segments"] = [[0, 3]]
        with self.assertRaisesRegex(ReviewError, "consecutive edge"):
            validate_patch(self.base, self.digest, patch)
        item["provisional_cutoff_segments"] = [[0, 1]]
        item["xy_status"] = "map_derived_provisional"
        with self.assertRaisesRegex(ReviewError, "cutoffs require inferred XY"):
            validate_patch(self.base, self.digest, patch)

    def test_later_height_annotation_keeps_units_and_target_date_separate(self):
        patch = copy.deepcopy(self.seed)
        annotation = {
            "source_label": "70'", "source_value_ft": 70, "converted_m": 21.336,
            "source_state": "1950-11", "scope": "Fixture roof-line annotation.",
            "target_date_applicability": "Unverified for January 1939.",
            "adopted_for_target_date": False,
        }
        patch["features"][0]["source_height_annotations"] = [annotation]
        validate_patch(self.base, self.digest, patch)
        annotation["converted_m"] = 70
        with self.assertRaisesRegex(ReviewError, "unit conversion"):
            validate_patch(self.base, self.digest, patch)
        annotation["converted_m"] = 21.336
        annotation["adopted_for_target_date"] = True
        with self.assertRaisesRegex(ReviewError, "unadopted for the target date"):
            validate_patch(self.base, self.digest, patch)

    def test_source_lightwell_refinements_preserve_the_open_regions(self):
        path = ROOT / "research/sanborn_highland/south_footprints_pixels.json"
        records = {item["id"]: item for item in json.loads(path.read_text())["features"]}
        cases = [
            ("s50_middle_shops", [[1910, 1020], [2180, 1020]], [2040, 1020]),
            ("s50_hotel_golden_envelope", [[2800, 1090], [3150, 1100],
                                           [2800, 1360], [3150, 1360]], [2980, 1360]),
        ]
        for fid, voids, retained in cases:
            item = records[fid]
            self.assertEqual(item["target_status_recommended"], "comparison_only")
            for point in voids:
                with self.subTest(feature=fid, point=point):
                    self.assertTrue(inside(point, item["previous_gross_pixel_ring"]))
                    self.assertFalse(inside(point, item["pixel_ring"]))
            self.assertTrue(inside(retained, item["pixel_ring"]))

    def test_expanded_review_preserves_comparisons_and_synthetic_bank_height(self):
        base, patch = load_patch(ROOT / "data/highland_stage0.json",
                                 ROOT / "data/highland_sanborn_review.json",
                                 ROOT / "research/sources.csv")
        items = {item["id"]: item for item in patch["features"]}
        frontage = items["n50_frontage_6765_6773_region"]
        self.assertFalse(frontage["comparison_only"])
        self.assertEqual(frontage["xy_status"], "inferred")
        self.assertTrue(frontage["provisional_cutoff_segments"])
        self.assertTrue(items["n50_intermediate_factory_stores"]["comparison_only"])
        tower = items["bank_tower_region_hypothesis"]
        continuation = items["bank_tower_continuation_hypothesis"]
        self.assertEqual(tower["footprint_local_m"], continuation["footprint_local_m"])
        self.assertEqual(continuation["base_z_m"] + continuation["height_m"], 52)
        self.assertEqual(tower["source_trace_id"], "n50_bank_tower_plan_region")
        self.assertEqual(tower["source_height_annotations"][0]["converted_m"], 55.7784)
        self.assertFalse(tower["source_height_annotations"][0]["adopted_for_target_date"])
        for fid in ["bank_upper_provisional", "bank_crown_provisional"]:
            old = items[fid]
            self.assertTrue(old["comparison_only"])
            self.assertFalse(old["collision"])
            self.assertEqual(old["xy_status"], "invented_placeholder")
            self.assertEqual(old["map_states"], [])


if __name__ == "__main__":
    unittest.main()
