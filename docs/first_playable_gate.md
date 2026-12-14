# First playable Unreal gate — started 13 December 2026

**Current status:** Build/verification automation prepared; native Unreal
compilation and gameplay remain unverified.

## Target and limitation

The first gate uses the **synthetic 29-primitive Highland Stage 0**. The
more historically grounded Sanborn review in the QGIS and Blender files is
separate and **has not been imported to Unreal**. This prevents a working
technical test from being misrepresented as an accurate January 1939 scene.

## What the new scripts do

1. tools/check_unreal_source.py validates the canonical and staged scene
   data, Unreal project/module/packaging/input settings and Editor Python syntax.
   It requires only a standard Python installation.
2. unreal/scripts/first_playable.ps1 runs the Python test suite and validation,
   compiles CaliforniaAutoClubEditor, generates the map and material, runs the
   Editor verifier, and packages a Windows Development build.
3. unreal/scripts/verify_highland.py runs inside Unreal after the map is
   generated. It verifies the map and material, one tagged scene actor,
   one PlayerStart, lighting, component IDs, and matching staged JSON.
   It writes Saved/FirstPlayable/editor_scene_verification.json.
4. GitHub source-validation.yml runs source-only tests on pushes and PRs.
5. GitHub unreal-first-playable.yml is a manual dispatch requiring a Windows
   self-hosted runner labeled unreal-engine with the engine, C++ compiler and
   UE_ENGINE_ROOT installed/configured. Dispatching without that runner
   will leave the job queued; hosted runners do not have Unreal Engine.

## Run the native build

On a Windows machine with Unreal Engine 5.4+ (match Visual Studio toolchain)
and Python 3.10+ installed, clone the repository and run in PowerShell from
the repository root:

    .\unreal\scripts\first_playable.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.4"

Replace the example directory with the actual engine location. To stop
after the Editor verification (no package), add the SkipPackaging switch.
Run the native script outside GitHub Actions if a self-hosted runner is not
available. Detailed manual driving checks are in unreal/README.md.

## Required gates (not yet passed)

- [ ] Native CaliforniaAutoClubEditor builds; engine/compiler versions recorded.
- [ ] Map Highland and material M_Stage0 are generated and saved.
- [ ] Editor verification file reports all expected generated scene components.
- [ ] Play-in-Editor car actually drives, brakes, reverses, resets and changes
      camera; pause resumes, collision blocks walls, inputs checked.
- [ ] Development Win64 package cooks and launches outside the Editor.
- [ ] Runtime/input/collision/performance results and failures recorded.

Unreal Engine is not installed in the current execution environment. These
scripts are prepared for the real build, not proof of successful native testing.

## Following milestone

Only after the Stage 0 executable works: create a separate, opt-in historical
review level that imports source-traced Sanborn polygons with correct local
metre to Unreal centimetre/axis conversions, road/sidewalk collision, safe
spawn, and a prominent provisional-geometry warning. The review scene must
exclude comparison-only shapes and must preserve the original Stage 0 project.
