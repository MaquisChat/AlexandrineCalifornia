# Unreal Stage 0 — synthetic driving harness

This is an initial **source project**, not a tested executable. Unreal Engine is not installed in the build workspace: the C++ project has **not been compiled**, the editor setup has **not been run**, and gameplay, controller input, cooking, packaging and performance remain **unverified**. The JSON producer and Blender/GIS work can be tested separately; their success does not validate this Unreal code.

The source uses an Unreal Engine **5.4 or newer API baseline**, including build-settings version V5. This is an intended minimum, not a tested compatibility claim. The project deliberately leaves **EngineAssociation empty**: select your installed UE5 release and record its exact version on the first native build. Use the same installation for the editor compile and package, and record any porting changes. Do not assume a particular later engine release is automatically compatible.

## What is implemented in source

- A flat-ground kinematic pawn with forward acceleration, braking, reverse, speed cap, smoothed bicycle-model steering, swept translation collision, proposed-orientation overlap checks, reset, pause/resume, chase camera and an unobstructed placeholder cockpit camera.
- Keyboard mappings and Xbox-style controller mappings. Controller labels may differ by device; none has been tested.
- A HUD that always identifies the scene as synthetic and handling as uncalibrated.
- A scene actor that creates Engine cube components from `Content/Prototype/highland_stage0.json`, enforcing schema version, finite positions, positive sizes, local metre axes and synthetic evidence flags. Invalid data stops scene construction with an Output Log error and HUD status.
- An editor Python script that copies the canonical JSON, creates an original single-color material, and creates `/Game/Maps/Highland` with the scene actor, player start and simple lighting. Subsequent setup runs replace only actors tagged `CAC_Stage0_Generated` and regenerate the material.

There is no historical vehicle model, tuned suspension, gravity integration, wheel/road contact physics, terrain following, traffic, pedestrians, streetcars, mission logic, save system or public release build. Road markings, widths, massing, colors and all dimensions remain invented placeholders. Translation sweeps and small integration steps reduce tunnelling; they are not a continuous swept-rotation solver. A collision stops the car rather than simulating an impact. The car stays at its spawn elevation on a synthetic flat scene.

## Coordinate and data contract

Edit the canonical scene at `../data/highland_stage0.json`, run the repository's validation/build command, then rerun the editor setup. Never hand-maintain divergent content JSON.

- Local research coordinates: X grid-east, Y grid-north, Z up, metres.
- Unreal coordinates: **X = 100 × east; Y = −100 × north; Z = 100 × up**, centimetres.
- Yaw: **Unreal yaw = −local heading_deg**. Zero faces east; local +90 faces north.
- Built-in Engine cube sides are 100 cm, so `size_m` is the component scale.
- The scene actor must stay at identity transform (position/rotation zero, scale one).
- `kind=boundary` components retain collision and are hidden during play. They are development limits, not historical objects.
- Original JSON uses an approximate geographic origin solely for planning; these boxes are not traced historical footprints.

## First build on Windows

Select an installed Unreal Engine 5 release meeting the intended source baseline and its supported C++ toolchain. Follow [Epic's Visual Studio setup documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine) and select the matching documentation version. The required editor plugins are enabled in the project file. The example command paths below use `UE_5.4` as a placeholder; replace that folder with the actual selected version.

1. Open `CaliforniaAutoClub.uproject` and allow Unreal to generate/build its C++ modules, or generate Visual Studio project files and build **CaliforniaAutoClubEditor / Development Editor / Win64**. No Starter Content or asset packs are needed.
2. If the startup map is missing on the first open, use a blank level. The setup step creates that map.
3. In **Tools → Execute Python Script** (or the Python execution command exposed by the installed version), select `scripts/setup_highland.py`. Save unrelated work first: this script loads the generated Highland level. It does not run in ordinary system Python.
4. Confirm `/Game/Maps/Highland` and `/Game/PrototypeAssets/M_Stage0` were saved, then press **Play**. An empty scene or error HUD is a failed setup, not a successful historical build.

An alternative command, after the C++ Editor target has compiled, is:

```powershell
$cacEditor = 'C:\Program Files\Epic Games\UE_5.4\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$cacProject = (Resolve-Path '.\CaliforniaAutoClub.uproject').Path
$cacSetup = (Resolve-Path '.\scripts\setup_highland.py').Path
& $cacEditor $cacProject "-ExecutePythonScript=$cacSetup" -unattended -log
```

Run from the `unreal` directory. Paths are examples; use the actual engine installation. Epic documents both full-editor `-ExecutePythonScript` and Python commandlet modes. The script uses editor level/actor subsystems, so the full-editor mode above is the intended first test. It exits after script completion. Consult the Output Log on any failure.

## Mac development

A supported Unreal Editor and matching Xcode/toolchain can be used to attempt the native Mac editor build. Follow [Epic's macOS development requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine), selecting the actual engine version. This repository does not establish that the user's particular Mac has adequate free storage or sustained performance. It contains no downloaded engine or SDK. A successful Mac editor test would not validate the Windows package; use a Windows build/test machine for that target.

## Controls

| Action | Keyboard | Xbox-style controller |
|---|---|---|
| Accelerate forward | W or Up | Right trigger |
| Brake, then reverse while held | S or Down | Left trigger |
| Steer | A/D or Left/Right | Left stick X |
| Brake without selecting reverse | Space | A |
| Reset to JSON spawn | R | Y |
| Chase/cockpit view | C | B |
| Pause / resume | P | Start / right special button |
| Leave Play-In-Editor | Esc | Editor command |

Development caps are 50.4 km/h forward and 16.2 km/h reverse. These values and all acceleration/braking parameters are arbitrary harness settings, not 1939 vehicle data. Speed is displayed in km/h and mph.

## Package only after the editor smoke test

Save the generated map and material. `DefaultEngine.ini` sets the startup and game map to `/Game/Maps/Highland`; `DefaultGame.ini` includes that map, cooks `/Game/PrototypeAssets`, and stages the scene JSON as an additional UFS directory. Runtime JSON reads use `FFileHelper` so they can pass through Unreal's packaged-file layer. The Python plugin is editor-only; the packaged scene is reconstructed by C++.

Use the editor's **Platforms → Windows → Package Project** and first choose a **Development** package. Or, from PowerShell:

```powershell
$cacUat = 'C:\Program Files\Epic Games\UE_5.4\Engine\Build\BatchFiles\RunUAT.bat'
$cacProject = (Resolve-Path '.\CaliforniaAutoClub.uproject').Path
$cacPackage = Join-Path (Get-Location) 'Saved\Packages\Windows'
& $cacUat BuildCookRun "-project=$cacProject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -map=/Game/Maps/Highland -stage -pak -archive "-archivedirectory=$cacPackage"
```

Do not distribute an incomplete cook or the source directory as though it were a game. Launch the produced executable on a clean target machine and check that the JSON is present through the packaged filesystem and all cubes/materials load. Native compile and package logs are required before marking the Unreal milestone complete.

## Required first-run acceptance checks

1. Native Editor target compiles with no C++/UHT errors; record engine/compiler versions.
2. Setup script completes, saves the generated map/material, and reruns without accumulating duplicate tagged actors.
3. HUD says the scene loaded and identifies the synthetic state. Confirm expected box count against the canonical JSON.
4. Forward, brake-to-stop, reverse, both steering directions, reset, both camera views and pause/resume work. Pause must stop movement, and the same pause binding must resume while paused. Test keyboard and at least one controller separately.
5. Drive straight into a building, curb and development barrier at low speed and at the harness cap. Stop before penetration; check corner turning and reverse recovery.
6. Reset returns to the configured spawn and heading. A deliberately invalid or missing scene file produces an explicit failure rather than claiming the scene is ready.
7. Verify east/north directions using the plan, and compare a known box dimension against the Blender/GIS export.
8. A Development package runs independently of the editor, loads the same scene and passes the same short drive. Record issues and frame times; no performance claim is made in this commit.

## Official implementation references

- [Python editor scripting](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python): editor-only Python and command-line invocation.
- [LevelEditorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorSubsystem): create, load and save levels.
- [MaterialEditingLibrary](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialEditingLibrary): create material expressions and connections.
- [Game mode configuration](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-mode-and-game-state-in-unreal-engine): global default game mode and map overrides.
- [Player input setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-user-inputs-in-unreal-engine): pawn input binding. This small harness explicitly selects legacy input classes to avoid binary input-action assets; reconsider Enhanced Input for the real game.
- [Packaging Unreal projects](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project): compile, cook, stage and package.

Documentation is versioned. These links are references, not evidence that this source has run successfully in any Unreal version.
