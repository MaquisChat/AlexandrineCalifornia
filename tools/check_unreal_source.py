#!/usr/bin/env python3
"""Engine-free Unreal source preflight, NOT a successful native compilation."""
from __future__ import annotations
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_source(root=ROOT):
    canonical = root / "data/highland_stage0.json"
    staged = root / "unreal/Content/Prototype/highland_stage0.json"
    if not canonical.exists() or not staged.exists() or canonical.read_bytes() != staged.read_bytes():
        raise RuntimeError("Unreal Stage 0 JSON missing or diverges from canonical source")
    scene = json.loads(canonical.read_text(encoding="utf-8"))
    if scene.get("schema_version") != 1 or not scene.get("primitives"):
        raise RuntimeError("Unknown Stage 0 schema")
    project = json.loads((root / "unreal/CaliforniaAutoClub.uproject").read_text(encoding="utf-8"))
    if not any(m.get("Name") == "CaliforniaAutoClub" and m.get("Type") == "Runtime"
               for m in project.get("Modules", [])):
        raise RuntimeError("CaliforniaAutoClub runtime module absent")
    for name in ("PythonScriptPlugin", "EditorScriptingUtilities"):
        if not any(p.get("Name") == name and p.get("Enabled")
                   for p in project.get("Plugins", [])):
            raise RuntimeError("Missing Unreal Editor plugin: " + name)
    cfg = (root / "unreal/Config/DefaultEngine.ini").read_text(encoding="utf-8")
    game = (root / "unreal/Config/DefaultGame.ini").read_text(encoding="utf-8")
    inputs = (root / "unreal/Config/DefaultInput.ini").read_text(encoding="utf-8")
    for marker in ("GameDefaultMap=/Game/Maps/Highland",
                   "GlobalDefaultGameMode=/Script/CaliforniaAutoClub.HighlandGameMode"):
        if marker not in cfg:
            raise RuntimeError("Unreal project config missing: " + marker)
    for marker in ('MapsToCook=(FilePath="/Game/Maps/Highland")',
                   'DirectoriesToAlwaysStageAsUFS=(Path="Prototype")'):
        if marker not in game:
            raise RuntimeError("Unreal package config missing: " + marker)
    for marker in ('AxisName="Drive"', 'AxisName="Steer"', 'AxisName="Brake"',
                   'ActionName="ResetCar"', 'ActionName="ToggleCamera"',
                   'ActionName="Pause"'):
        if marker not in inputs:
            raise RuntimeError("Unreal input mapping missing: " + marker)
    for rel in ("unreal/scripts/setup_highland.py", "unreal/scripts/verify_highland.py"):
        path = root / rel
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return {"status": "SOURCE_ONLY_ENGINE_NOT_COMPILED",
            "stage0_primitives": len(scene["primitives"]), "gameplay_tested": False}


if __name__ == "__main__":
    print(json.dumps(check_source(), indent=2))
