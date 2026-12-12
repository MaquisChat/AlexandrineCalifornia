#!/usr/bin/env python3
"""Build a separate Blender review scene from a checksum-bound Sanborn patch.

Run with Blender::

  blender --background --python-exit-code 1 --python tools/build_sanborn_scene.py -- \
    --patch data/highland_sanborn_review.json --output examples/highland_sanborn_review --render

No canonical JSON, Stage 0 Blender file, or Unreal file is overwritten. Exact
polygon XY is transferred; extrusion heights remain provisional. Source-state
and previous-review comparisons remain in a separate hidden collection and are
not exported to OBJ.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import blender_blockout as stage
from sanborn_scene_contract import load_patch, signed_area, summary


DISCLAIMER = "SANBORN REVIEW | January 1939 inferred | XY and heights provisional"


def extrude(feature, target):
    """Extrude a simple polygon; tessellate caps so concavities remain exact."""
    ring = feature["footprint_local_m"][:-1]
    if signed_area(feature["footprint_local_m"]) < 0:
        ring = list(reversed(ring))
    z, height = feature["base_z_m"], feature["height_m"]
    bottom = [(x, y, z) for x, y in ring]
    top = [(x, y, z + height) for x, y in ring]
    planar = [Vector((x, y, 0)) for x, y in ring]
    lookup = {(v.x, v.y): i for i, v in enumerate(planar)}
    # The tested distribution exposes tessellation indices; other Blender builds
    # return the original vectors. A single ring has the same flat index order.
    triangles = [tuple(v if isinstance(v, int) else lookup[(v.x, v.y)] for v in triangle)
                 for triangle in tessellate_polygon([planar])]
    n = len(ring)
    faces = [tuple(reversed(t)) for t in triangles]
    faces += [tuple(i + n for i in t) for t in triangles]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh = bpy.data.meshes.new(feature["id"] + "_Mesh")
    mesh.from_pydata(bottom + top, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(feature["id"], mesh)
    target.objects.link(obj)
    obj.data.materials.append(stage.material(feature["id"] + "_ReviewMaterial", feature["color_rgb"]))
    obj["feature_id"] = feature["id"]
    obj["display_name"] = feature["name"]
    obj["geometry_status"] = "provisional_review"
    obj["kind"] = feature["kind"]
    obj["xy_status"] = feature["xy_status"]
    obj["z_status"] = feature["z_status"]
    obj["target_date_status"] = feature["target_date_status"]
    obj["source_ids_json"] = json.dumps(feature["source_ids"])
    obj["evidence_ids_json"] = json.dumps(feature.get("evidence_ids", []))
    obj["map_states_json"] = json.dumps(feature["map_states"])
    obj["transform_id"] = feature["transform_id"]
    obj["uncertainty_m"] = feature["uncertainty_m"]
    obj["height_m__provisional"] = height
    obj["collision_requested"] = feature["collision"]
    obj["comparison_only"] = feature["comparison_only"]
    obj["notes"] = feature["notes"]
    obj["geometry_semantics"] = feature.get("geometry_semantics", "Synthetic review surface")
    obj["provisional_cutoff_segments_json"] = json.dumps(feature.get("provisional_cutoff_segments", []))
    obj["source_height_annotations_json"] = json.dumps(feature.get("source_height_annotations", []))
    obj["comparison_reason"] = feature.get("comparison_reason", "")
    obj["review_record_json"] = json.dumps(feature, sort_keys=True)
    if feature["comparison_only"]:
        obj.hide_render = True
        obj.display_type = "WIRE"
    expected = bottom + top
    error = max(abs(vertex.co[axis] - expected[i][axis])
                for i, vertex in enumerate(mesh.vertices) for axis in range(3))
    if error > 1e-4:
        raise RuntimeError(f"Polygon vertex transfer failed for {feature['id']}: {error} m")
    if json.loads(obj["review_record_json"]) != feature:
        raise RuntimeError(f"Evidence metadata transfer failed for {feature['id']}")
    if len(triangles) != n - 2:
        raise RuntimeError(f"Unexpected cap triangulation for {feature['id']}")
    footprint_area = abs(signed_area(feature["footprint_local_m"]))
    triangulated_area = sum(abs((ring[b][0] - ring[a][0]) * (ring[c][1] - ring[a][1])
                               - (ring[b][1] - ring[a][1]) * (ring[c][0] - ring[a][0])) / 2
                            for a, b, c in triangles)
    if abs(triangulated_area - footprint_area) > max(1e-3, footprint_area * 1e-6):
        raise RuntimeError(f"Cap triangulation changed polygon area for {feature['id']}")
    edge_uses = Counter(tuple(sorted((face[i], face[(i + 1) % len(face)])))
                        for face in faces for i in range(len(face)))
    if any(count != 2 for count in edge_uses.values()):
        raise RuntimeError(f"Extrusion is not a closed two-manifold: {feature['id']}")
    return obj, {
        "id": feature["id"], "footprint_vertex_count": n,
        "mesh_vertex_count": len(mesh.vertices), "max_vertex_transfer_error_m": error,
        "footprint_area_m2": footprint_area, "triangulated_area_m2": triangulated_area,
        "closed_manifold_edges": True,
        "metadata_roundtrip": True, "comparison_only": feature["comparison_only"],
    }


def reframe(scene, objects):
    overview = next(o for o in scene.objects if o.name.startswith("Overview__"))
    visible = [o for o in objects if not o.hide_render]
    points = [o.matrix_world @ Vector(c) for o in visible for c in o.bound_box]
    minimum = Vector(tuple(min(p[k] for p in points) for k in range(3)))
    maximum = Vector(tuple(max(p[k] for p in points) for k in range(3)))
    center = (minimum + maximum) / 2
    span = max(maximum.x - minimum.x, maximum.y - minimum.y)
    overview.location = center + Vector((span, -1.15 * span, 0.95 * span))
    overview.rotation_euler = (center - overview.location).to_track_quat("-Z", "Y").to_euler()
    inverse = overview.rotation_euler.to_matrix().transposed()
    relative = [inverse @ (p - center) for p in points]
    width = max(p.x for p in relative) - min(p.x for p in relative)
    height = max(p.y for p in relative) - min(p.y for p in relative)
    aspect = scene.render.resolution_x / scene.render.resolution_y
    overview.data.ortho_scale = max(width, height * aspect) * 1.13
    return overview


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=ROOT / "data/highland_stage0.json")
    parser.add_argument("--patch", type=Path, default=ROOT / "data/highland_sanborn_review.json")
    parser.add_argument("--catalog", type=Path, default=ROOT / "research/sources.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "examples/highland_sanborn_review")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--render-driver", action="store_true")
    parsed = parser.parse_args(args)
    base_raw = parsed.base.read_bytes()
    base, patch = load_patch(parsed.base, parsed.patch, parsed.catalog)
    output = parsed.output.resolve()
    protected_dirs = {ROOT / "data", ROOT / "examples/highland_stage0", ROOT / "unreal/Content/Prototype"}
    if any(output == p.resolve() or p.resolve() in output.parents for p in protected_dirs):
        raise ValueError("Review output must be separate from canonical data, Stage 0 examples, and Unreal")
    # Validate before mkdir/output. The original base file is only ever read.
    output.mkdir(parents=True, exist_ok=True)
    build_base = copy.deepcopy(base)
    build_base["scene_id"] = patch["scene_id"]
    build_base["bounds_m"] = patch.get("bounds_m", base["bounds_m"])
    scene, original_objects = stage.setup_scene(build_base)
    originals = []
    for obj in original_objects:
        if obj["feature_id"] in patch["remove_feature_ids"]:
            bpy.data.objects.remove(obj, do_unlink=True)
        else:
            obj["review_role"] = "retained_synthetic_stage0"
            obj["xy_status"] = "invented_placeholder"
            obj["z_status"] = "invented_placeholder"
            originals.append(obj)
    candidates = stage.collection("04_Sanborn_candidate__XY_AND_HEIGHTS_PROVISIONAL", scene.collection)
    comparisons = stage.collection("05_Source_and_previous_review_comparisons", scene.collection)
    comparisons.hide_render = True
    comparisons.hide_viewport = True
    new_objects, checks = [], []
    for feature in patch["features"]:
        target = comparisons if feature["comparison_only"] else candidates
        obj, check = extrude(feature, target)
        new_objects.append(obj)
        checks.append(check)
    scene["historical_status"] = DISCLAIMER
    scene["review_patch_sha256"] = hashlib.sha256(parsed.patch.read_bytes()).hexdigest()
    scene["base_scene_sha256"] = patch["base_scene_sha256"]
    scene["target_date"] = patch["target_date"]
    scene["review_patch_json"] = json.dumps(patch, sort_keys=True)
    scene["removed_base_ids_json"] = json.dumps(patch["remove_feature_ids"])
    scene["rollback"] = "Open the unchanged highland_stage0.blend or rebuild data/highland_stage0.json."
    scene["unreal_status"] = "Review polygons have not been transferred to or tested in Unreal."
    scene.render.stamp_note_text = "CALIFORNIA AUTO CLUB | " + DISCLAIMER
    scene.render.stamp_font_size = 14
    bpy.context.view_layer.update()
    overview = reframe(scene, originals + new_objects)
    scene.camera = overview
    blend_path = output / "highland_sanborn_review.blend"
    obj_path = output / "highland_sanborn_review.obj"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    # Include visible candidate geometry and retained scale car only; the hidden
    # source-state and previous-review comparisons are absent from the OBJ.
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj.type == "MESH" and not obj.hide_render and not obj.get("comparison_only", False))
    bpy.ops.wm.obj_export(filepath=str(obj_path), export_selected_objects=True,
                         forward_axis="Y", up_axis="Z", export_materials=True, apply_modifiers=True)
    outputs = [blend_path.name, obj_path.name, obj_path.with_suffix(".mtl").name]
    if parsed.render:
        scene.render.filepath = str(output / "render.png")
        bpy.ops.render.render(write_still=True)
        outputs.append("render.png")
    if parsed.render_driver:
        scene.camera = next(o for o in scene.objects if o.name.startswith("Driver_view__"))
        scene.render.filepath = str(output / "driver.png")
        bpy.ops.render.render(write_still=True)
        scene.camera = overview
        outputs.append("driver.png")
    if parsed.base.read_bytes() != base_raw:
        raise RuntimeError("Base scene changed during build; review outputs require investigation")
    report = summary(base, patch)
    report.update({
        "blender_version": bpy.app.version_string,
        "units": "metres", "axes": "X=grid east,Y=grid north,Z=up",
        "review_patch_sha256": scene["review_patch_sha256"],
        "mesh_vertex_checks": checks,
        "comparison_only_collection_hidden": True,
        "comparison_collection_name": comparisons.name,
        "comparison_only_objects_exported_to_obj": 0,
        "retained_boxes_verified": [],
        "outputs": outputs,
        "unreal_tested": False,
        "historical_accuracy_claim": False,
    })
    by_id = {p["id"]: p for p in base["primitives"]}
    for obj in originals:
        source = by_id[obj["feature_id"]]
        dimensions = [max(v.co[k] for v in obj.data.vertices) - min(v.co[k] for v in obj.data.vertices) for k in range(3)]
        if any(abs(a - b) > 1e-4 for a, b in zip(dimensions, source["size_m"])):
            raise RuntimeError(f"Retained base box changed dimensions: {obj.name}")
        report["retained_boxes_verified"].append(obj["feature_id"])
    (output / "scene_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("CAC_SANBORN_REVIEW_REPORT " + json.dumps({
        "scene_id": patch["scene_id"], "candidate_count": report["candidate_count"],
        "comparison_only_count": report["comparison_only_count"], "base_modified": False,
        "max_vertex_transfer_error_m": max(c["max_vertex_transfer_error_m"] for c in checks),
    }))


if __name__ == "__main__":
    main()
