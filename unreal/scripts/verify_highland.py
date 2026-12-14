"""Unreal Editor smoke gate for the synthetic Highland Stage 0 map.

Checks editor-generated assets and instanced geometry, not driving or packaging.
"""
from __future__ import annotations
from collections import Counter
import hashlib
import json
from pathlib import Path
import unreal

REPO = Path(__file__).resolve().parents[2]
MAP = "/Game/Maps/Highland"
MATERIAL = "/Game/PrototypeAssets/M_Stage0"
TAG = "CAC_Stage0_Generated"


def check(condition, message):
    if not condition:
        raise RuntimeError("CAC_EDITOR_VERIFY_FAILED: " + message)


def main():
    canonical = REPO / "data/highland_stage0.json"
    content_dir = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()))
    staged = content_dir / "Prototype/highland_stage0.json"
    check(canonical.is_file() and staged.is_file(), "canonical or staged JSON missing")
    raw = canonical.read_bytes()
    check(raw == staged.read_bytes(), "staged JSON differs from canonical data")
    scene = json.loads(raw)
    expected_ids = {p["id"] for p in scene["primitives"]}
    check(len(expected_ids) == len(scene["primitives"]), "duplicate primitive IDs")
    for name in ("HighlandScene", "HighlandGameMode", "Stage0CarPawn"):
        check(unreal.load_class(None, "/Script/CaliforniaAutoClub." + name) is not None,
              "missing compiled C++ class: " + name)
    check(unreal.load_asset(MATERIAL) is not None, "generated material missing")
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    check(levels.load_level(MAP), "cannot load the generated Highland map")
    actor_subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    tagged = [a for a in actor_subsystem.get_all_level_actors()
              if TAG in [str(t) for t in a.tags]]
    counts = Counter(a.get_class().get_name() for a in tagged)
    for klass, expected in {"HighlandScene": 1, "PlayerStart": 1,
                            "DirectionalLight": 2, "SkyAtmosphere": 1}.items():
        check(counts[klass] == expected,
              f"expected {expected} tagged {klass}; observed {counts[klass]}")
    check(len(tagged) == 5, "unexpected number of generated actors")
    scene_actor = next(a for a in tagged if a.get_class().get_name() == "HighlandScene")
    components = scene_actor.get_components_by_class(unreal.StaticMeshComponent)
    component_ids = {str(t) for c in components for t in c.component_tags}
    missing = sorted(expected_ids - component_ids)
    check(not missing, "C++ scene components missing: " + repr(missing[:8]))
    report = {
        "result": "EDITOR_SCENE_VALIDATED_NOT_GAMEPLAY_TESTED",
        "scene": scene["scene_id"],
        "synthetic_only": True,
        "canonical_sha256": hashlib.sha256(raw).hexdigest(),
        "expected_primitive_count": len(expected_ids),
        "matched_component_count": len(expected_ids),
        "tagged_actors": dict(counts),
        "historical_review_imported": False,
        "gameplay_tested": False,
    }
    saved_dir = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()))
    dest = saved_dir / "FirstPlayable"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "editor_scene_verification.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    unreal.log("CAC_FIRST_PLAYABLE_EDITOR_SCENE_OK " + json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
