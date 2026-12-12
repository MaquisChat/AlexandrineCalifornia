"""Validate the reversible Sanborn review layer without promoting it to Stage 0.

The patch refers to an exact base-file digest. Applying it means constructing an
in-memory review scene; this module never writes the base scene or Unreal data.
Map-space XY, vertical massing, and January 1939 attribution are separate claims.
Only the Python standard library is required.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from scene_contract import SceneError, footprint_corners, validate_scene


class ReviewError(SceneError):
    """The review layer is incomplete, incompatible, or overclaims its evidence."""


def number(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ReviewError(f"{where}: expected a finite number")
    return float(value)


def vector(value, length, where):
    if not isinstance(value, list) or len(value) != length:
        raise ReviewError(f"{where}: expected {length} coordinates")
    return [number(v, f"{where}[{i}]") for i, v in enumerate(value)]


def text(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ReviewError(f"{where}: expected nonempty text")
    return value


def signed_area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])) / 2


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def on_segment(p, a, b, tolerance=1e-8):
    return (abs(cross(a, b, p)) <= tolerance
            and min(a[0], b[0]) - tolerance <= p[0] <= max(a[0], b[0]) + tolerance
            and min(a[1], b[1]) - tolerance <= p[1] <= max(a[1], b[1]) + tolerance)


def intersects(a, b, c, d):
    ca, cb, cc, cd = cross(a, b, c), cross(a, b, d), cross(c, d, a), cross(c, d, b)
    if ca * cb < 0 and cc * cd < 0:
        return True
    return (on_segment(c, a, b) or on_segment(d, a, b)
            or on_segment(a, c, d) or on_segment(b, c, d))


def inside(point, ring):
    """Point in a simple ring, including its boundary."""
    x, y = point
    result = False
    for a, b in zip(ring, ring[1:]):
        if on_segment(point, a, b):
            return True
        if (a[1] > y) != (b[1] > y):
            crossing_x = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x < crossing_x:
                result = not result
    return result


def validate_ring(value, bounds, where):
    if not isinstance(value, list) or len(value) < 4:
        raise ReviewError(f"{where}: expected a closed simple polygon ring")
    ring = [vector(p, 2, f"{where}[{i}]") for i, p in enumerate(value)]
    if ring[0] != ring[-1]:
        raise ReviewError(f"{where}: ring must be explicitly closed")
    vertices = ring[:-1]
    if len({tuple(p) for p in vertices}) != len(vertices):
        raise ReviewError(f"{where}: repeated polygon vertex")
    if abs(signed_area(ring)) < 0.01:
        raise ReviewError(f"{where}: footprint has zero or negligible area")
    minx, miny, maxx, maxy = bounds
    if any(not (minx <= x <= maxx and miny <= y <= maxy) for x, y in vertices):
        raise ReviewError(f"{where}: footprint lies outside review bounds; check projected versus local metres")
    n = len(vertices)
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            if intersects(ring[i], ring[i + 1], ring[j], ring[j + 1]):
                raise ReviewError(f"{where}: self-intersecting polygon")
    return ring


def validate_patch(base, base_sha256, patch, known_source_ids=None):
    """Check all claims and geometry before any Blender output is created."""
    validate_scene(base, known_source_ids)
    if not isinstance(patch, dict) or type(patch.get("review_schema_version")) is not int or patch.get("review_schema_version") != 1:
        raise ReviewError("review_schema_version must be integer 1")
    text(patch.get("scene_id"), "scene_id")
    text(patch.get("notes"), "notes")
    if patch.get("target_date") != "1939-01":
        raise ReviewError("This review contract requires target_date 1939-01")
    if patch.get("base_scene_sha256") != base_sha256:
        raise ReviewError("Base scene checksum mismatch; review/rebase the patch against this base before building")
    if patch.get("coordinate_system") != base["coordinate_system"]:
        raise ReviewError("Review coordinate_system must equal the base frame and origin exactly")
    bounds = vector(patch.get("bounds_m", base["bounds_m"]), 4, "bounds_m")
    if bounds[0] >= bounds[2] or bounds[1] >= bounds[3] or max(abs(v) for v in bounds) > 10000:
        raise ReviewError("Invalid local review bounds")
    base_ids = {p["id"] for p in base["primitives"]}
    removed = patch.get("remove_feature_ids")
    if not isinstance(removed, list) or any(not isinstance(v, str) for v in removed):
        raise ReviewError("remove_feature_ids must be a string array")
    if len(set(removed)) != len(removed) or set(removed) - base_ids:
        raise ReviewError("remove_feature_ids has duplicates or unknown base features")
    features = patch.get("features")
    if not isinstance(features, list) or not features:
        raise ReviewError("A review patch needs at least one feature")
    ids = base_ids - set(removed)
    has_candidate = False
    for i, feature in enumerate(features):
        where = f"features[{i}]"
        if not isinstance(feature, dict):
            raise ReviewError(f"{where}: expected object")
        fid = text(feature.get("id"), f"{where}.id")
        if fid in ids:
            raise ReviewError(f"{where}: duplicate feature id {fid}")
        ids.add(fid)
        for field in ["name", "notes", "transform_id"]:
            text(feature.get(field), f"{where}.{field}")
        if feature.get("kind") not in {"ground", "road", "sidewalk", "landmark", "mass", "boundary"}:
            raise ReviewError(f"{where}: invalid kind")
        ring = validate_ring(feature.get("footprint_local_m"), bounds, f"{where}.footprint_local_m")
        number(feature.get("base_z_m"), f"{where}.base_z_m")
        if number(feature.get("height_m"), f"{where}.height_m") <= 0:
            raise ReviewError(f"{where}: height_m must be positive")
        if feature.get("xy_status") not in {"map_derived_provisional", "inferred", "invented_placeholder"}:
            raise ReviewError(f"{where}: XY must remain explicitly provisional or inferred")
        if feature.get("z_status") not in {"invented_placeholder", "inferred"}:
            raise ReviewError(f"{where}: Z heights must remain explicitly provisional")
        if feature.get("target_date_status") not in {"inferred_for_1939", "not_asserted_for_1939"}:
            raise ReviewError(f"{where}: January 1939 attribution cannot be declared documented by this patch")
        for field in ["collision", "comparison_only"]:
            if not isinstance(feature.get(field), bool):
                raise ReviewError(f"{where}.{field}: expected boolean")
        if feature["target_date_status"] == "not_asserted_for_1939" and not feature["comparison_only"]:
            raise ReviewError(f"{where}: undated/later-only geometry must be comparison_only")
        if feature["comparison_only"] and feature["collision"]:
            raise ReviewError(f"{where}: comparison-only geometry cannot request collision")
        if not feature["comparison_only"]:
            has_candidate = True
        sources = feature.get("source_ids")
        if not isinstance(sources, list) or any(not isinstance(s, str) or not s for s in sources):
            raise ReviewError(f"{where}.source_ids: expected source IDs")
        if known_source_ids is not None and set(sources) - known_source_ids:
            raise ReviewError(f"{where}: unknown source IDs {set(sources) - known_source_ids}")
        states = feature.get("map_states")
        if not isinstance(states, list) or any(not isinstance(s, str) or not s for s in states):
            raise ReviewError(f"{where}.map_states: expected source-state labels")
        if feature["xy_status"] != "invented_placeholder":
            if not sources or not states or feature["transform_id"] == "provisional_layout":
                raise ReviewError(f"{where}: map-derived XY needs source IDs, map states and a real transform ID")
        elif feature["transform_id"] != "provisional_layout":
            raise ReviewError(f"{where}: invented XY uses transform_id provisional_layout")
        uncertainty = number(feature.get("uncertainty_m"), f"{where}.uncertainty_m")
        if uncertainty <= 0:
            raise ReviewError(f"{where}: uncertainty_m must be positive; zero precision is not supported")
        color = vector(feature.get("color_rgb"), 3, f"{where}.color_rgb")
        if any(c < 0 or c > 1 for c in color):
            raise ReviewError(f"{where}: color components must be in [0,1]")
        evidence = feature.get("evidence_ids", [])
        if not isinstance(evidence, list) or any(not isinstance(s, str) or not s for s in evidence):
            raise ReviewError(f"{where}.evidence_ids: expected string array")
        if "geometry_semantics" in feature:
            text(feature["geometry_semantics"], f"{where}.geometry_semantics")
        cutoffs = feature.get("provisional_cutoff_segments", [])
        if not isinstance(cutoffs, list):
            raise ReviewError(f"{where}.provisional_cutoff_segments: expected segment array")
        for segment in cutoffs:
            if (not isinstance(segment, list) or len(segment) != 2
                    or any(type(index) is not int for index in segment)
                    or not 0 <= segment[0] < len(ring) - 1
                    or segment[1] != segment[0] + 1):
                raise ReviewError(f"{where}: cutoff segment must index a consecutive edge of the closed ring")
        if len({tuple(segment) for segment in cutoffs}) != len(cutoffs):
            raise ReviewError(f"{where}: duplicate cutoff segment")
        if cutoffs:
            text(feature.get("geometry_semantics"), f"{where}.geometry_semantics")
            text(feature.get("boundary_note"), f"{where}.boundary_note")
            if feature["xy_status"] != "inferred":
                raise ReviewError(f"{where}: provisional component cutoffs require inferred XY")
        annotations = feature.get("source_height_annotations", [])
        if not isinstance(annotations, list):
            raise ReviewError(f"{where}.source_height_annotations: expected annotation array")
        for annotation in annotations:
            if not isinstance(annotation, dict) or annotation.get("adopted_for_target_date") is not False:
                raise ReviewError(f"{where}: source-state height annotations must remain unadopted for the target date")
            for field in ["source_label", "source_state", "scope", "target_date_applicability"]:
                text(annotation.get(field), f"{where}.source_height_annotations.{field}")
            feet = number(annotation.get("source_value_ft"), f"{where}.source_height_annotations.source_value_ft")
            metres = number(annotation.get("converted_m"), f"{where}.source_height_annotations.converted_m")
            if feet <= 0 or abs(metres - feet * 0.3048) > 1e-8:
                raise ReviewError(f"{where}: source height unit conversion must preserve international feet to metres")
    if not has_candidate:
        raise ReviewError("At least one provisional candidate must be visible")
    spawn = base["spawn"]["position_m"]
    if not (bounds[0] < spawn[0] < bounds[2] and bounds[1] < spawn[1] < bounds[3]):
        raise ReviewError("Spawn lies outside review bounds")
    supporting_roads = []
    for item in base["primitives"]:
        if item["id"] not in removed and item["kind"] == "road" and item["collision"]:
            supporting_roads.append((footprint_corners(item), item["center_m"][2] + item["size_m"][2] / 2))
    for item in features:
        if item["kind"] == "road" and not item["comparison_only"] and item["collision"]:
            supporting_roads.append((item["footprint_local_m"], item["base_z_m"] + item["height_m"]))
    if not any(inside(spawn[:2], ring) and top < spawn[2] for ring, top in supporting_roads):
        raise ReviewError("Review spawn has no collidable candidate road below it")
    return patch


def source_ids(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [row["source_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ReviewError("Source catalog has duplicate IDs")
    return set(ids)


def load_patch(base_path, patch_path, catalog_path=None):
    base_raw = Path(base_path).read_bytes()
    patch_raw = Path(patch_path).read_bytes()
    base, patch = json.loads(base_raw), json.loads(patch_raw)
    known = source_ids(catalog_path) if catalog_path else None
    validate_patch(base, hashlib.sha256(base_raw).hexdigest(), patch, known)
    return base, patch


def summary(base, patch):
    return {
        "review_scene_id": patch["scene_id"],
        "target_date": patch["target_date"],
        "base_scene_sha256": patch["base_scene_sha256"],
        "base_modified": False,
        "unreal_modified": False,
        "removed_base_ids": patch["remove_feature_ids"],
        "retained_base_count": len(base["primitives"]) - len(patch["remove_feature_ids"]),
        "candidate_count": sum(not f["comparison_only"] for f in patch["features"]),
        "comparison_only_count": sum(f["comparison_only"] for f in patch["features"]),
        "features": [{"id": f["id"], "area_m2": abs(signed_area(f["footprint_local_m"])),
                      "xy_status": f["xy_status"], "z_status": f["z_status"],
                      "target_date_status": f["target_date_status"], "height_m": f["height_m"],
                      "uncertainty_m": f["uncertainty_m"], "comparison_only": f["comparison_only"]}
                     for f in patch["features"]],
    }


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=root / "data/highland_stage0.json")
    parser.add_argument("--patch", type=Path, default=root / "data/highland_sanborn_review.json")
    parser.add_argument("--catalog", type=Path, default=root / "research/sources.csv")
    args = parser.parse_args()
    base, patch = load_patch(args.base, args.patch, args.catalog)
    print(json.dumps(summary(base, patch), indent=2))


if __name__ == "__main__":
    main()
