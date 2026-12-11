#!/usr/bin/env python3
"""Build an original, explicitly provisional Highland blockout in Blender.

Run through Blender, not an ordinary Python interpreter::

    blender --background --python-exit-code 1 --python tools/blender_blockout.py -- \
      --input data/highland_stage0.json --output build/highland --render

The input is a modeling experiment, not a measured historical reconstruction.
All geometry is made from original primitives; no archival image pixels are used.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


DISCLAIMER = "STAGE 0: provisional geometry; historical dimensions unverified"


def finite_vector(value, length, field):
    if not isinstance(value, list) or len(value) != length:
        raise ValueError(f"{field} must be a list of {length} numbers")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in value):
        raise ValueError(f"{field} must contain finite numbers")
    return value


def validate_scene(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Expected scene schema_version 1")
    if not isinstance(data.get("scene_id"), str) or not data["scene_id"].strip():
        raise ValueError("scene_id must be a nonempty string")
    coordinate_system = data.get("coordinate_system")
    if not isinstance(coordinate_system, dict):
        raise ValueError("coordinate_system must be documented")
    bounds = finite_vector(data.get("bounds_m"), 4, "bounds_m")
    if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
        raise ValueError("bounds_m must be ordered [minx,miny,maxx,maxy]")
    spawn = data.get("spawn")
    if not isinstance(spawn, dict):
        raise ValueError("spawn must be an object")
    finite_vector(spawn.get("position_m"), 3, "spawn.position_m")
    heading = spawn.get("heading_deg")
    if isinstance(heading, bool) or not isinstance(heading, (int, float)) or not math.isfinite(heading):
        raise ValueError("spawn.heading_deg must be finite")
    primitives = data.get("primitives")
    if not isinstance(primitives, list) or not primitives:
        raise ValueError("primitives must be a nonempty list")
    ids = set()
    for index, item in enumerate(primitives):
        prefix = f"primitives[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{prefix} must be an object")
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id or item_id in ids:
            raise ValueError(f"{prefix}.id must be a unique nonempty string")
        ids.add(item_id)
        for field in ["name", "kind", "geometry_status"]:
            if not isinstance(item.get(field), str) or not item[field]:
                raise ValueError(f"{prefix}.{field} must be a nonempty string")
        finite_vector(item.get("center_m"), 3, prefix + ".center_m")
        size = finite_vector(item.get("size_m"), 3, prefix + ".size_m")
        if min(size) <= 0:
            raise ValueError(f"{prefix}.size_m must be positive")
        color = finite_vector(item.get("color_rgb"), 3, prefix + ".color_rgb")
        if min(color) < 0 or max(color) > 1:
            raise ValueError(f"{prefix}.color_rgb must be between 0 and 1")
        rotation = item.get("rotation_deg")
        if isinstance(rotation, bool) or not isinstance(rotation, (int, float)) or not math.isfinite(rotation):
            raise ValueError(f"{prefix}.rotation_deg must be finite")
        if not isinstance(item.get("collision"), bool):
            raise ValueError(f"{prefix}.collision must be a boolean")
        if not isinstance(item.get("source_ids"), list) or any(not isinstance(v, str) for v in item["source_ids"]):
            raise ValueError(f"{prefix}.source_ids must be a string list")
    return data


def collection(name, parent):
    result = bpy.data.collections.new(name)
    parent.children.link(result)
    return result


def move_to_collection(obj, target):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    target.objects.link(obj)


def material(name, rgb, roughness=0.75):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*rgb, 1.0)
    result.use_nodes = True
    bsdf = result.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return result


def cube(name, center, size, target, mat=None, rotation=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name + "_Mesh"
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = math.radians(rotation)
    move_to_collection(obj, target)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def camera(name, location, look_at, target, orthographic=False):
    data = bpy.data.cameras.new(name)
    result = bpy.data.objects.new(name, data)
    target.objects.link(result)
    result.location = location
    result.rotation_euler = (Vector(look_at) - result.location).to_track_quat("-Z", "Y").to_euler()
    if orthographic:
        data.type = "ORTHO"
    data.clip_end = 3000.0
    return result


def build_car(spawn, target):
    """Original scale proxy. It deliberately represents no historical car make."""
    pos = spawn["position_m"]
    heading = math.radians(spawn["heading_deg"])
    car_root = bpy.data.objects.new("Scale_car__NOT_PERIOD_ASSET", None)
    target.objects.link(car_root)
    car_root.location = pos
    car_root.rotation_euler.z = heading
    car_root["historical_status"] = "invented placeholder; not vehicle research"
    body_mat = material("Car_oxblood", (0.39, 0.065, 0.035), 0.4)
    rubber = material("Car_tires", (0.035, 0.04, 0.045), 0.9)
    chrome = material("Car_trim", (0.46, 0.49, 0.48), 0.4)
    for name, center, size, mat in [
        ("Car_body", (0, 0, 0), (4.5, 1.8, 0.65), body_mat),
        ("Car_roof", (-0.22, 0, 0.99), (2.24, 1.68, 0.13), body_mat),
        ("Car_hood", (1.48, 0, 0.26), (1.18, 1.72, 0.25), body_mat),
        ("Car_front_bumper", (2.3, 0, -0.12), (0.15, 1.93, 0.14), chrome),
        ("Car_rear_bumper", (-2.3, 0, -0.12), (0.15, 1.93, 0.14), chrome),
    ]:
        obj = cube(name, center, size, target, mat)
        obj.parent = car_root
    # Open window apertures keep the inspection camera usable inside the proxy.
    for x in [-1.24, 0.81]:
        for y in [-0.77, 0.77]:
            pillar = cube(f"Car_pillar_{x}_{y}", (x, y, 0.58), (0.10, 0.08, 0.72), target, body_mat)
            pillar.parent = car_root
    for x in [-1.42, 1.42]:
        for y in [-0.92, 0.92]:
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.38, depth=0.19, location=(x, y, -pos[2] + 0.38), rotation=(math.pi / 2, 0, 0))
            obj = bpy.context.object
            obj.name = f"Car_wheel_{x}_{y}"
            move_to_collection(obj, target)
            obj.data.materials.append(rubber)
            obj.parent = car_root
    return car_root


def setup_scene(data):
    # A dedicated new scene leaves any pre-existing scene/data untouched.
    scene = bpy.data.scenes.new(data["scene_id"] + "__generated")
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene["historical_status"] = DISCLAIMER
    scene["source_schema_version"] = data["schema_version"]
    scene["coordinate_system_json"] = json.dumps(data["coordinate_system"], sort_keys=True)
    root = scene.collection
    geometry = collection("01_Provisional_scene_geometry", root)
    car_collection = collection("02_Original_scale_car", root)
    presentation = collection("03_Cameras_and_lights", root)
    mats = {}
    objects = []
    for item in data["primitives"]:
        key = tuple(item["color_rgb"])
        if key not in mats:
            mats[key] = material("Blockout_" + "_".join(str(round(v * 255)) for v in key), key)
        obj = cube(item["id"], item["center_m"], item["size_m"], geometry, mats[key], item["rotation_deg"])
        obj["feature_id"] = item["id"]
        obj["display_name"] = item["name"]
        obj["kind"] = item["kind"]
        obj["geometry_status"] = item["geometry_status"]
        obj["source_ids_json"] = json.dumps(item["source_ids"])
        obj["collision_requested"] = item["collision"]
        obj["input_center_m"] = item["center_m"]
        obj["input_size_m"] = item["size_m"]
        if item["kind"] == "boundary":
            obj.hide_render = True
            obj.display_type = "WIRE"
        for extra in ["notes", "evidence_status", "existence_status", "dimensions_status"]:
            if extra in item:
                obj[extra] = json.dumps(item[extra]) if isinstance(item[extra], (dict, list)) else str(item[extra])
        objects.append(obj)
    build_car(data["spawn"], car_collection)
    minx, miny, maxx, maxy = data["bounds_m"]
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    span = max(maxx - minx, maxy - miny)
    max_height = max(item["center_m"][2] + item["size_m"][2] / 2 for item in data["primitives"])
    look_at = Vector((cx, cy, max_height * 0.12))
    overview = camera("Overview__unverified_geometry", (cx + span, cy - span * 1.15, span * 0.95), look_at, presentation, orthographic=True)
    overview.data.ortho_scale = span * 1.30
    scene.camera = overview
    heading = math.radians(data["spawn"]["heading_deg"])
    pos = Vector(data["spawn"]["position_m"])
    eye = pos + Vector((-0.4 * math.cos(heading), -0.4 * math.sin(heading), 0.7))
    forward = Vector((math.cos(heading), math.sin(heading), 0.0))
    driver = camera("Driver_view__scale_check", eye, eye + forward * 20, presentation)
    driver.data.lens = 28
    # Soft daylight supports inspection; the colors and shadows are not historical claims.
    world = bpy.data.worlds.new("Blockout_daylight")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.65, 0.72, 0.80, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.65
    scene.world = world
    sun_data = bpy.data.lights.new("Daylight_sun", "SUN")
    sun_data.energy = 2.1
    sun_data.angle = math.radians(18)
    sun = bpy.data.objects.new("Daylight_sun", sun_data)
    presentation.objects.link(sun)
    sun.rotation_euler = (math.radians(30), math.radians(-25), math.radians(-25))
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False  # Works in Blender builds without OpenImageDenoise.
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.render.use_stamp = True
    scene.render.use_stamp_date = False
    scene.render.use_stamp_time = False
    scene.render.use_stamp_render_time = False
    scene.render.use_stamp_frame = False
    scene.render.use_stamp_scene = False
    scene.render.use_stamp_camera = False
    scene.render.use_stamp_filename = False
    scene.render.use_stamp_note = True
    scene.render.stamp_note_text = "CALIFORNIA AUTO CLUB | HIGHLAND | " + DISCLAIMER
    scene.render.stamp_font_size = 15
    scene.render.stamp_foreground = (1, 1, 1, 1)
    scene.render.stamp_background = (0.025, 0.035, 0.04, 0.85)
    scene["camera_notes"] = "Overview/driver views are synthetic inspection cameras, not recovered archival camera poses."
    # Frame the complete primitive bounding boxes in the orthographic overview.
    bpy.context.view_layer.update()
    inverse_rotation = overview.rotation_euler.to_matrix().transposed()
    corners = [inverse_rotation @ (obj.matrix_world @ Vector(corner) - look_at) for obj in objects for corner in obj.bound_box]
    width = max(v.x for v in corners) - min(v.x for v in corners)
    height = max(v.y for v in corners) - min(v.y for v in corners)
    aspect = scene.render.resolution_x / scene.render.resolution_y
    overview.data.ortho_scale = max(width, height * aspect) * 1.14
    return scene, objects


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Output directory (generated files are replaced)")
    parser.add_argument("--render", action="store_true", help="Render the overview as render.png using CPU Cycles")
    parser.add_argument("--render-driver", action="store_true", help="Also render the synthetic cockpit view")
    parsed = parser.parse_args(args)
    raw = parsed.input.read_bytes()
    data = validate_scene(json.loads(raw))
    output = parsed.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    scene, objects = setup_scene(data)
    blend_path = output / "highland_stage0.blend"
    obj_path = output / "highland_stage0.obj"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    # Export only this dedicated scene's source geometry and original scale car.
    # Blender uses the same X-east/Y-north/Z-up metres convention as the input.
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj.type == "MESH")
    bpy.ops.wm.obj_export(filepath=str(obj_path), export_selected_objects=True, forward_axis="Y", up_axis="Z", export_materials=True, apply_modifiers=True)
    if parsed.render:
        scene.render.filepath = str(output / "render.png")
        bpy.ops.render.render(write_still=True)
    if parsed.render_driver:
        scene.camera = next(o for o in scene.objects if o.name.startswith("Driver_view__"))
        scene.render.filepath = str(output / "driver.png")
        bpy.ops.render.render(write_still=True)
        scene.camera = next(o for o in scene.objects if o.name.startswith("Overview__"))
    report = {
        "schema_version": 1,
        "scene_id": data["scene_id"],
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "blender_version": bpy.app.version_string,
        "units": "metres",
        "axes": "X east, Y north, Z up",
        "geometry_status": "invented_placeholder",
        "historical_accuracy_claim": False,
        "source_primitive_count": len(data["primitives"]),
        "mesh_count": sum(o.type == "MESH" for o in scene.objects),
        "primitive_dimensions_checked": [],
        "outputs": [blend_path.name, obj_path.name, obj_path.with_suffix(".mtl").name],
        "rendered": parsed.render,
        "driver_rendered": parsed.render_driver,
        "note": DISCLAIMER,
    }
    for obj, item in zip(objects, data["primitives"]):
        # Local mesh dimensions remain unchanged even if a source box is rotated.
        local = [max(v.co[k] for v in obj.data.vertices) - min(v.co[k] for v in obj.data.vertices) for k in range(3)]
        if any(abs(a - b) > 1e-4 for a, b in zip(local, item["size_m"])):
            raise RuntimeError(f"Dimension transfer failed for {item['id']}")
        report["primitive_dimensions_checked"].append({"id": item["id"], "size_m": local, "center_m": list(obj.location)})
    if parsed.render:
        report["outputs"].append("render.png")
    if parsed.render_driver:
        report["outputs"].append("driver.png")
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("CAC_BLENDER_REPORT " + json.dumps({k: report[k] for k in ["scene_id", "source_primitive_count", "mesh_count", "rendered"]}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"CAC_BLENDER_ERROR: {exc}", file=sys.stderr)
        raise
