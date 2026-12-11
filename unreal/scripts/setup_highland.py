"""Run inside Unreal Editor after the C++ Editor target has compiled.

Creates generated assets only: /Game/Maps/Highland and /Game/PrototypeAssets/M_Stage0.
Rerunning rebuilds this generated map; keep hand-authored levels under other names.
Python is an editor dependency, not part of the packaged game's execution.
"""
from pathlib import Path
import shutil
import sys

import unreal


REPOSITORY = Path(__file__).resolve().parents[2]
MAP_PATH = "/Game/Maps/Highland"
MATERIAL_PATH = "/Game/PrototypeAssets/M_Stage0"
GENERATED_TAG = "CAC_Stage0_Generated"


def read_scene():
    # Reuse the repository's pure-Python validator rather than a second producer contract.
    tools_directory = REPOSITORY / "tools"
    sys.path.insert(0, str(tools_directory))
    from scene_contract import load_scene

    source = REPOSITORY / "data" / "highland_stage0.json"
    if not source.is_file():
        raise RuntimeError(f"Missing canonical scene: {source}")
    source_catalog = REPOSITORY / "research" / "sources.csv"
    scene = load_scene(source, source_catalog)
    # Source references can establish existence/context while dimensions remain invented.
    # The importer retains the explicit geometry-status guard, not an empty-source rule.
    for primitive in scene.get("primitives", []):
        if primitive.get("geometry_status") != "invented_placeholder":
            raise RuntimeError("This setup accepts only explicitly synthetic Stage 0 geometry")
    destination = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())) / "Prototype" / source.name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return scene


def make_material():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = unreal.load_asset(MATERIAL_PATH)
    if material is None:
        material = asset_tools.create_asset("M_Stage0", "/Game/PrototypeAssets", unreal.Material, unreal.MaterialFactoryNew())
    if material is None:
        raise RuntimeError("Could not create Stage 0 material")
    library = unreal.MaterialEditingLibrary
    library.delete_all_material_expressions(material)
    color = library.create_material_expression(material, unreal.MaterialExpressionVectorParameter, -300, 0)
    color.set_editor_property("parameter_name", "Color")
    color.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
    roughness = library.create_material_expression(material, unreal.MaterialExpressionConstant, -300, 150)
    roughness.set_editor_property("r", 0.9)
    if not library.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR):
        raise RuntimeError("Could not connect material base color")
    if not library.connect_material_property(roughness, "", unreal.MaterialProperty.MP_ROUGHNESS):
        raise RuntimeError("Could not connect material roughness")
    library.recompile_material(material)
    if not unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False):
        raise RuntimeError("Could not save Stage 0 material")


def main():
    scene = read_scene()
    scene_class = unreal.load_class(None, "/Script/CaliforniaAutoClub.HighlandScene")
    mode_class = unreal.load_class(None, "/Script/CaliforniaAutoClub.HighlandGameMode")
    if scene_class is None or mode_class is None:
        raise RuntimeError("Compile CaliforniaAutoClubEditor and restart the Editor before setup")
    make_material()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
        if not levels.load_level(MAP_PATH):
            raise RuntimeError(f"Cannot load generated map {MAP_PATH}")
        # Preserve any non-generated actor the user may have added. Only our tagged actors
        # are replaced; the generated scene itself is reconstructed from canonical JSON.
        for actor in actors.get_all_level_actors():
            if GENERATED_TAG in [str(tag) for tag in actor.tags]:
                actors.destroy_actor(actor)
    elif not levels.new_level(MAP_PATH):
        raise RuntimeError(f"Cannot create map {MAP_PATH}")

    def spawn(actor_class, label, location=None, rotation=None):
        actor = actors.spawn_actor_from_class(
            actor_class, location or unreal.Vector(0, 0, 0), rotation or unreal.Rotator(0, 0, 0)
        )
        if actor is None:
            raise RuntimeError(f"Cannot spawn {label}")
        actor.set_actor_label(label)
        actor.tags = [unreal.Name(GENERATED_TAG)]
        return actor

    spawn(scene_class, "Stage0_SyntheticScene")
    x, y, z = scene["spawn"]["position_m"]
    spawn(unreal.PlayerStart, "Stage0_PlayerStart", unreal.Vector(100 * x, -100 * y, 100 * z),
          unreal.Rotator(0, -scene["spawn"]["heading_deg"], 0))
    sun = spawn(unreal.DirectionalLight, "Stage0_Sun", unreal.Vector(0, 0, 1000), unreal.Rotator(-50, -30, 0))
    sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun_component.set_intensity(3.0)
    sun_component.set_editor_property("atmosphere_sun_light", True)
    # A second dim directional light gives a modest fill without sky capture or imported assets.
    fill = spawn(unreal.DirectionalLight, "Stage0_Fill", unreal.Vector(0, 0, 1000), unreal.Rotator(-25, 150, 0))
    fill_component = fill.get_component_by_class(unreal.DirectionalLightComponent)
    fill_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    fill_component.set_intensity(0.6)
    fill_component.set_editor_property("cast_shadows", False)
    fill_component.set_editor_property("atmosphere_sun_light", False)
    spawn(unreal.SkyAtmosphere, "Stage0_Sky")
    # The committed DefaultEngine.ini establishes project startup/game maps and game mode.
    # Store the map override too so opening this level directly still chooses the correct pawn.
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", mode_class)
    if not levels.save_current_level():
        raise RuntimeError("Could not save generated Highland map")
    unreal.log("California Auto Club Stage 0 map and material generated. Press Play; engine validation is still required.")


if __name__ == "__main__":
    main()
