# California Auto Club

A historical Hollywood driving project. The working setting is circa January
1939, with a proposed route along Hollywood Boulevard from Highland toward Vine.

**Current stage: original geometry prototype and research foundation.** The
Blender and QGIS generators have been run and checked. The Unreal starter is
source code that still requires native compilation and gameplay testing.

![Highland Stage 0 overview: synthetic, unmeasured geometry](docs/images/highland_overview.png)

This image shows a development blockout, not a reconstruction of the actual 1939
architecture. Roads, curbs, dimensions, heights and precise placements are
explicitly provisional. The landmark stack is a location/scale stand-in, not a
model of the First National Bank's architectural design.

## Start here

| Document | Purpose |
| --- | --- |
| [BUILD.md](BUILD.md) | Build plan, current status, milestones and acceptance criteria |
| [Task backlog](docs/task_backlog.csv) | 32 tasks with dependencies, owners, completion criteria and progress |
| [First-block brief](docs/first_block_brief.md) | Scope and assumptions for the Highland test |
| [Validation results](docs/validation.md) | What has actually run, and what remains unverified |
| [Research register](research/README.md) | Sources, inspection notes and historical limitations |
| [Unreal instructions](unreal/README.md) | Compile, create the map, drive and package on a machine with Unreal |
| [Original specification](brainstorm.md) | Project rationale and platform discussion |

## Open the generated prototype

Small reference snapshots are included in [examples/highland_stage0](examples/highland_stage0/):

- Open `highland_stage0.blend` in Blender for the editable metric scene.
- Open `highland_stage0.qgz` in QGIS, keeping `highland_stage0.gpkg` beside it.
- Import `highland_stage0.obj` with its companion `.mtl` into a compatible model viewer.

These are source-scene snapshots, not an executable game. Their input hash and
checks are recorded alongside them. Regenerate after changing the scene JSON.

## Validate without installing Blender, QGIS or Unreal

Python 3.10 or newer is sufficient for these checks; no pip packages are required.

```sh
git clone https://github.com/MaquisChat/AlexandrineCalifornia.git
cd AlexandrineCalifornia
python3 -m unittest discover -s tests -v
python3 tools/build.py --validate-only
```

## Generate the assets

Edit [data/highland_stage0.json](data/highland_stage0.json). The current Stage 0
has a shared scene definition consumed by three separate representations:
QGIS polygons, Blender meshes, and Unreal runtime boxes. This validates a common
coordinate/scale convention; it is not yet an importer for measured historical
GIS features or finished Blender meshes into Unreal.

The complete command below was exercised with Blender 4.3.2 and PyQGIS 3.40.6 on
Linux. Give `--qgis-python` an interpreter that can import `qgis`; its location
depends on your installation.

```sh
python3 tools/build.py --qgis-python /usr/bin/python3 --render
```

Outputs appear in `build/highland/`: a `.blend` scene, OBJ/MTL export, a GeoPackage,
QGIS project, renders and validation reports. The same JSON is copied into
`unreal/Content/Prototype/` for the engine. No archive images are downloaded or
used as textures by the build.

To build just the Blender representation:

```sh
python3 tools/build.py --skip-qgis --render
```

Or run Blender directly, supplying its actual executable path if it is not on PATH:

```sh
blender --background --threads 4 --python-exit-code 1 --python tools/blender_blockout.py -- --input data/highland_stage0.json --output build/highland --render --render-driver
```

See [Blender details](docs/blender.md) for cameras, exports and rendering notes.
The QGIS script can also run independently:

```sh
/usr/bin/python3 tools/qgis_blockout.py --input data/highland_stage0.json --output build/highland
```

## Drive it in Unreal: next verification gate

The [Unreal project](unreal/CaliforniaAutoClub.uproject) implements a small C++
kinematic driving harness with keyboard/controller mappings, acceleration,
braking, reverse, reset, pause, chase/cockpit views and collision queries. Handling
is deliberately uncalibrated; no historical vehicle physics are claimed.

Compile its Editor target on a machine with Unreal and the matching C++ toolchain,
then run `unreal/scripts/setup_highland.py` inside the editor. It creates the map
and material from the canonical scene definition. Follow the complete
[setup and packaging instructions](unreal/README.md).

**No Unreal executable has been compiled, packaged or playtested in the current
workspace.** Source validation and Blender renders do not establish gameplay,
controller compatibility, collision quality or frame rate.

## Research progress

The active catalog preserves 31 source IDs. H01 and H03 have now been visually
inspected. This corrected an earlier interpretation: **H03 is a theatre-sign
close-up, not a matching whole-street nighttime view of H01.** The evidence notes
separate what the photographs show from claims in catalog descriptions.

Map reproductions establish sheet **1048** as the south frontage and point to
**1019** for the north frontage. Their dates/revisions need reconciliation before
dimensions can replace the invented prototype values. No historical map has yet
been georeferenced and no exact 1939 curb geometry has been established.

## Source and output organization

```text
data/                         Canonical provisional scene
tools/                        Validation and GIS/Blender generators
tests/                        Coordinate, schema and provenance checks
research/                     Source catalog and inspection findings
unreal/                       Native engine source and editor setup
docs/                         Plan details, validation and original previews
examples/highland_stage0/      Small generated reference snapshots
build/                        Local regenerated outputs, ignored by Git
```

Original archived photographs and report scans are excluded from version control.
Their access/reuse status is tracked in the research records. The generated
prototype uses original geometry and materials; future production assets still
require their own source and rights checks.
