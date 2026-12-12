# Sanborn review scene: separate from the playable Stage 0

The review patch replaces selected Stage 0 boxes with simple polygon extrusions
in a separate Blender scene. It preserves the source footprint vertices and
keeps horizontal geometry, vertical massing, and January 1939 attribution as
separate evidence fields. It does not update the canonical Stage 0 JSON or its
Unreal copy. No Unreal collision or driving result is implied by the Blender
preview.

## Validate and build

From the repository root:

```bash
python3 tools/sanborn_scene_contract.py
blender --background --python-exit-code 1 --python tools/build_sanborn_scene.py -- --patch data/highland_sanborn_review.json --output examples/highland_sanborn_review --render --render-driver
```

The output contains the editable review `.blend`, metre-based `.obj`/`.mtl`,
overview and optional driver PNGs, and `scene_report.json`. Existing generated
files in the review output directory may be replaced. The builder refuses the
canonical data, Stage 0 examples, and Unreal prototype output directories.

Revert the view by opening the unchanged Stage 0 `.blend` or rebuilding from
`data/highland_stage0.json`. There is no automatic promotion to the canonical
scene. A changed base checksum requires an explicit review/rebase of the patch.

## Patch contract

`data/highland_sanborn_review.json` uses an independent `review_schema_version: 1`
envelope. It has these required top-level fields:

| Field | Meaning |
| --- | --- |
| `scene_id` | Identifier for the separate review scene |
| `target_date` | Exactly `1939-01`; the target, not a map date |
| `base_scene_sha256` | SHA-256 of the exact original Stage 0 JSON bytes |
| `coordinate_system` | Exact copy of the Stage 0 frame and origin metadata |
| `remove_feature_ids` | IDs removed only while constructing the review scene |
| `features` | Candidate or comparison polygon extrusions |
| `notes` | Scope and limitations of the review |
| `bounds_m` | Optional explicit local review bounds; defaults to Stage 0 bounds |

Each feature has `id`, `name`, `kind`, `footprint_local_m`, `base_z_m`, `height_m`,
`xy_status`, `z_status`, `target_date_status`, `source_ids`, `map_states`,
`transform_id`, `uncertainty_m`, `notes`, `color_rgb`, `collision`, and
`comparison_only`. `evidence_ids` is an optional string list. The footprint must
be one closed, simple ring in **local metres**; convert EPSG:32611 coordinates by
subtracting the unchanged Stage 0 UTM origin. Holes and multipolygons must be
resolved into separate reviewed features, not silently dropped.

XY can be `map_derived_provisional`, `inferred`, or `invented_placeholder`.
Derived/inferred XY requires a source, map-state label, real transformation ID,
and positive positional uncertainty. The special transform ID
`provisional_layout` is reserved for invented XY. The uncertainty value records
the research assessment; the builder validates its presence and sign but cannot
verify that assessment from the polygon alone.

Z can only be `invented_placeholder` or `inferred`. A documented story count does
not establish a height in metres. All review extrusions remain provisional.
Target-date status can only be `inferred_for_1939` or `not_asserted_for_1939`.
The latter must be `comparison_only: true` and `collision: false`. Source-date
labels such as `1919` and `1950-11` are preserved without turning them into a
claim of January 1939 continuity.

## Blender presentation and verification

Visible candidates are in `04_Sanborn_candidate__XY_AND_HEIGHTS_PROVISIONAL`.
Later or unresolved comparison shapes are in
`05_Later_map_comparison__NOT_ASSERTED_FOR_1939`, hidden in both viewport and
render by default. Enable that collection for comparison. Its shapes are wire
objects and retain `hide_render`; they are excluded from OBJ export. Retained
Stage 0 boxes keep an explicit `retained_synthetic_stage0` review role.

Every new mesh stores its complete feature record in `review_record_json`, plus
separate source IDs, map-state labels, transformation ID, XY uncertainty,
provisional height, and target-date status. The build verifies each transferred
vertex within 0.1 mm (a software-transfer tolerance, **not historical precision**),
metadata round-trip, and unchanged dimensions of retained boxes. If a patch
removes roads, validation requires a collidable visible road below the unchanged
spawn. That geometric check does not establish driving behaviour or Unreal
collision.

The tests exercise changed-base rejection, confusion between local and projected
coordinates, polygon failures, unsupported provenance, source omissions,
comparison-only leakage, missing spawn-road replacements, and byte-preserving
validation. Run them with the existing suite:

```bash
python3 -m unittest discover -s tests -v
```

## Actual-data validation - 12 December 2026

The prepared source data were built in QGIS 3.40.6 and Blender 4.3.2. These are
software-transfer and review-output checks; they do not establish exact January
1939 geometry, surveyed dimensions, or Unreal behaviour.

### QGIS

`tools/build_sanborn_qgis.py` generated an offline project and GeoPackage in
`examples/highland_sanborn_review/`. The default view shows provisional January
1939 candidates over the revised 1950 rasters. Source-date groups, modern
controls/residuals, and the original synthetic Stage 0 comparison can be toggled
separately.

| GeoPackage layer | Features |
| --- | ---: |
| `candidate_1939` | 7 |
| `street_reservations` | 3 |
| `footprints_1919` | 15 |
| `footprints_1950` | 20 |
| `controls` | 29 |
| `residuals` | 58 |
| `stage0_comparison` | 29 |

All seven layers reopen with valid, nonempty geometries in EPSG:32611. Every
source field's QVariant type and subtype, all original attribute values, and
the complete geometry WKB were preserved on GeoPackage readback. The four
georeferenced rasters also load in EPSG:32611. The generated project, GeoPackage,
and complete raster directory were copied into a fresh temporary directory and
reopened: all eleven layers remained valid and resolved entirely beneath that
new directory. Feature counts and field schemas matched. No online basemap is
required.

The QGIS overview was visually inspected. Its scale is in metres and its arrow
indicates grid north. The legend explicitly distinguishes source-state outlines
from January 1939 inference, labels street reservations as distinct from curbs,
and describes positional allowances as working review values rather than
confidence intervals or guaranteed bounds. Disagreement between candidate
outlines and nominal street-reservation guides remains visible; no outline has
been snapped to an assumed curb to conceal that uncertainty. The full execution
record is `qgis_report.json`.

### Blender and preservation of the base

The actual review extrusions passed vertex transfer, cap-area preservation,
closed-manifold edge, and evidence-metadata round-trip checks. Maximum recorded
vertex transfer error was approximately 0.00000757 m; that is only Blender's
numeric transfer error, not the precision of the historical reconstruction.
The retained ground and four development boundaries preserve their original
dimensions. All thirteen later-state comparison shells were absent from the
portable OBJ and hidden in the review scene. The complete feature-level record
is `scene_report.json`.

The final patch contains twenty visible features: seven source-traced building
shells, two explicitly synthetic bank upper masses, and eleven provisional road
or sidewalk surfaces. Thirteen later-state comparison shells are hidden by
default. The intersection initially exhibited a coplanar overlap artifact; the
synthetic Highland road was split into two slabs abutting the Hollywood slab.
The final overview and driver images were regenerated and visually inspected:
the black intersection artifact is absent and the source building polygons are
unchanged. This correction does not establish historical carriageway or curb
dimensions.

The unchanged canonical JSON SHA-256 is:

```text
3f0223cb4fd44730641f72b3aa261616ea9e9a13b66474b5b305151225a77555
```

The canonical JSON and its Unreal copy remained byte-identical. All twenty
Python tests passed again with the final prepared data. Unreal compilation, gameplay,
collision and packaged execution have not been run for this review patch.
