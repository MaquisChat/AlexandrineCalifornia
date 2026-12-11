"""Validate the portable Stage 0 scene. Only Python's standard library is used.

This contract preserves the distinction between a reference source and measured
geometry. The Stage 0 seed intentionally has no measured historic dimensions.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path


class SceneError(ValueError):
    """A scene is unsafe or ambiguous to import."""


def _number(value, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SceneError(f"{where}: expected a number")
    if not math.isfinite(value):
        raise SceneError(f"{where}: expected a finite number")
    return float(value)


def _vector(value, n: int, where: str) -> list[float]:
    if not isinstance(value, list) or len(value) != n:
        raise SceneError(f"{where}: expected a {n}-element array")
    return [_number(v, f"{where}[{i}]") for i, v in enumerate(value)]


def validate_scene(scene: dict, known_source_ids: set[str] | None = None) -> dict:
    if not isinstance(scene, dict) or type(scene.get("schema_version")) is not int or scene.get("schema_version") != 1:
        raise SceneError("Only schema_version 1 is supported")
    if not isinstance(scene.get("scene_id"), str) or not scene["scene_id"]:
        raise SceneError("scene_id must be a nonempty string")
    frame = scene.get("coordinate_system", {})
    if not isinstance(frame, dict):
        raise SceneError("coordinate_system must be an object")
    if frame.get("units") != "metres" or frame.get("projected_crs") != "EPSG:32611":
        raise SceneError("Stage 0 expects metres in EPSG:32611")
    if frame.get("local_axes") != "X=grid east,Y=grid north,Z=up":
        raise SceneError("Unrecognized local axis convention")
    origin = frame.get("geographic_origin", {})
    if not isinstance(origin, dict):
        raise SceneError("geographic_origin must be an object")
    lon = _number(origin.get("longitude"), "origin.longitude")
    lat = _number(origin.get("latitude"), "origin.latitude")
    if not (-120 <= lon <= -114 and 0 < lat < 84):
        raise SceneError("Origin must lie in the northern UTM zone 11 coverage")
    minx, miny, maxx, maxy = _vector(scene.get("bounds_m"), 4, "bounds_m")
    if not (minx < maxx and miny < maxy):
        raise SceneError("bounds_m is empty or reversed")
    spawn = scene.get("spawn", {})
    if not isinstance(spawn, dict):
        raise SceneError("spawn must be an object")
    sx, sy, sz = _vector(spawn.get("position_m"), 3, "spawn.position_m")
    _number(spawn.get("heading_deg"), "spawn.heading_deg")
    if not (minx < sx < maxx and miny < sy < maxy and sz > 0):
        raise SceneError("Spawn must be inside the scene and above its zero datum")
    primitives = scene.get("primitives")
    if not isinstance(primitives, list) or not primitives:
        raise SceneError("At least one primitive is required")
    ids: set[str] = set()
    road_at_spawn = False
    allowed_kinds = {"ground", "road", "sidewalk", "landmark", "mass", "boundary"}
    for i, item in enumerate(primitives):
        where = f"primitives[{i}]"
        if not isinstance(item, dict):
            raise SceneError(f"{where}: expected object")
        fid = item.get("id")
        if not isinstance(fid, str) or not fid or fid in ids:
            raise SceneError(f"{where}: missing or duplicate id {fid!r}")
        ids.add(fid)
        for field in ("name", "notes"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise SceneError(f"{where}.{field}: expected a nonempty string")
        if item.get("kind") not in allowed_kinds:
            raise SceneError(f"{where}: unsupported kind")
        cx, cy, cz = _vector(item.get("center_m"), 3, f"{where}.center_m")
        dx, dy, dz = _vector(item.get("size_m"), 3, f"{where}.size_m")
        if min(dx, dy, dz) <= 0:
            raise SceneError(f"{where}: every size must be positive")
        angle = _number(item.get("rotation_deg"), f"{where}.rotation_deg")
        colour = _vector(item.get("color_rgb"), 3, f"{where}.color_rgb")
        if any(c < 0 or c > 1 for c in colour):
            raise SceneError(f"{where}: colors must be in [0, 1]")
        if not isinstance(item.get("collision"), bool):
            raise SceneError(f"{where}: collision must be a boolean")
        if item.get("geometry_status") not in {"invented_placeholder", "inferred", "documented"}:
            raise SceneError(f"{where}: missing geometry_status")
        sources = item.get("source_ids")
        if not isinstance(sources, list) or any(not isinstance(s, str) for s in sources):
            raise SceneError(f"{where}: source_ids must be a string array")
        if known_source_ids is not None and set(sources) - known_source_ids:
            raise SceneError(f"{where}: unknown source ids {set(sources) - known_source_ids}")
        if item["geometry_status"] == "documented" and not sources:
            raise SceneError(f"{where}: documented geometry needs supporting sources")
        if item["kind"] == "road":
            theta = math.radians(-angle)
            rx = (sx-cx)*math.cos(theta) - (sy-cy)*math.sin(theta)
            ry = (sx-cx)*math.sin(theta) + (sy-cy)*math.cos(theta)
            road_at_spawn |= abs(rx) <= dx/2 and abs(ry) <= dy/2 and cz+dz/2 < sz
    if not road_at_spawn:
        raise SceneError("Spawn is not over a road primitive")
    return scene


def load_scene(path: str | Path, source_catalog: str | Path | None = None) -> dict:
    known = None
    if source_catalog:
        with Path(source_catalog).open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        known = {row["source_id"] for row in rows}
        if len(known) != len(rows):
            raise SceneError("Source catalog has duplicate IDs")
    with Path(path).open(encoding="utf-8") as stream:
        scene = json.load(stream)
    return validate_scene(scene, known)


def unreal_position(point_m: list[float]) -> list[float]:
    """ENU/grid frame to left-handed Unreal centimetres: X east, Y south, Z up."""
    x, y, z = _vector(point_m, 3, "position")
    return [100*x, -100*y, 100*z]


def source_digest(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def footprint_corners(item: dict) -> list[tuple[float, float]]:
    """Return a closed CCW local-metre box footprint, including its rotation."""
    cx, cy, _ = item["center_m"]
    dx, dy, _ = item["size_m"]
    t = math.radians(item["rotation_deg"])
    points = []
    for x, y in [(-dx/2,-dy/2),(dx/2,-dy/2),(dx/2,dy/2),(-dx/2,dy/2)]:
        points.append((cx+x*math.cos(t)-y*math.sin(t), cy+x*math.sin(t)+y*math.cos(t)))
    return points + [points[0]]
