# California Auto Club

A historical Hollywood driving project. The working setting is circa January
1939, with a proposed route along Hollywood Boulevard from Highland toward Vine.

**Current stage: synthetic scene foundation plus a separate Sanborn
geometry review.** The 12 December review compares sheets 1019 and 1048 from
1919 and the corrected 1950 volume, with independent control checks and explicit
January 1939 attribution limits. The Unreal starter still requires native
compilation and gameplay testing.

**New review:** [illustrated comparison](examples/highland_sanborn_review/highland_sanborn_comparison.pdf)
· [GIS and source guide](research/sanborn_highland/README.md)
· [validation](docs/validation_sanborn_2026-12-12.md)
· [review scene contract](docs/sanborn_scene_patch.md).
The canonical Stage 0 remains unchanged. Publication and continued source-led
expansion were authorized on 12 December; see the
[progress and expansion plan](docs/autonomous_expansion_plan.md).

![Expanded Highland review: provisional source-traced geometry and height stand-ins](examples/highland_sanborn_review/render.png)

The current review contains ten provisional building/frontage components. Their
source traces, date assumptions and uncertainty remain explicit. The bank's
upper placement follows a printed corner-tower region; its metric heights remain
synthetic. Curbs, grade and detailed architecture are unverified. Open gaps mark
unresolved geometry, not established vacant land.

## Start here

| Document | Purpose |
| --- | --- |
| [BUILD.md](BUILD.md) | Build plan, current status, milestones and acceptance criteria |
| [Task backlog](docs/task_backlog.csv) | 32 tasks with dependencies, owners, completion criteria and progress |
| [First-block brief](docs/first_block_brief.md) | Scope and assumptions for the Highland test |
| [Validation results](docs/validation.md) | What has actually run, and what remains unverified |
| [Sanborn review validation](docs/validation_sanborn_2026-12-12.md) | Independent map checks, dated geometry and provisional scene results |
| [Expansion validation](docs/validation_expansion_2026-12-12.md) | Three additional frontage components, tower placement, light wells and new diagnostics |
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

The active catalog preserves the original 31 source IDs and adds seventeen
Sanborn, control, widening, plan, inventory and photograph references. H01 and H03 have been visually
inspected. This corrected an earlier interpretation: **H03 is a theatre-sign
close-up, not a matching whole-street nighttime view of H01.** The evidence notes
separate what the photographs show from claims in catalog descriptions.

Native sheets **1048** (south frontage) and **1019** (north frontage) have now
been traced and georeferenced for the 1919 and corrected-through-1950 states.
The [Sanborn review](research/sanborn_highland/README.md) includes 37 source-state
outlines/regions and ten provisional January 1939 building/frontage components. Southern
placements agree with withheld City controls at 1.3–1.4 m RMS; revised northern
1019 has approximately 7.3 m RMS off-frontage discrepancy and remains explicitly
provisional. Highland's nominal 100-foot reservation is supported before the
target date, but exact curbs, metric heights and many plan details remain open.

The [expansion evidence](research/sanborn_highland/expansion_2026-12-12.md)
adds pre-target support for the 6765–6773 frontage and two Pickwick-associated
components, preserves source light wells, and interprets the edition's roof-line
height symbols without adopting them as verified January 1939 dimensions.

## Source and output organization

```text
data/                         Canonical provisional scene
tools/                        Validation and GIS/Blender generators
tests/                        Coordinate, schema and provenance checks
research/                     Source catalog and inspection findings
unreal/                       Native engine source and editor setup
docs/                         Plan details, validation and original previews
examples/highland_stage0/      Small generated reference snapshots
examples/highland_sanborn_review/  Offline GIS, provisional scene and comparison report
build/                        Local regenerated outputs, ignored by Git
```

Original archived photographs and third-party report scans are excluded from
the review package. Four public-domain LOC Sanborn review sheets and two
edition-key images are retained as
reproducible GIS inputs, with MapSnap/OpenStreetMap annotation attribution and
source records. The generated scene uses simple geometry and materials, without
archive imagery as textures. Source terms are recorded in the research guide.
