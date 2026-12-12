# Sanborn review scene: separate from the playable Stage 0

The review patch replaces selected Stage 0 boxes with simple polygon extrusions
in a separate Blender scene. It preserves the source footprint vertices and
keeps horizontal geometry, vertical massing, and January 1939 attribution as
separate evidence fields. It does not update the canonical Stage 0 JSON or its
Unreal copy. No Unreal collision or driving result is implied by the Blender
preview.

This document describes the expanded review built on 12 December 2026. The
[initial checkpoint](validation_sanborn_2026-12-12.md) remains a record of the
first seven-component candidate. The [expanded validation report](validation_expansion_2026-12-12.md)
records the current ten-component candidate and its additional diagnostics.

## Validate and build

From the repository root:

```bash
/usr/bin/python3 tools/build_sanborn_evidence.py --skip-rasters
/usr/bin/python3 tools/build_sanborn_qgis.py
python3 tools/sanborn_scene_contract.py
blender --background --python-exit-code 1 --python tools/build_sanborn_scene.py -- --patch data/highland_sanborn_review.json --output examples/highland_sanborn_review --render --render-driver
```

The evidence builder uses the system Python with GDAL, PyProj, NumPy and Pillow;
the QGIS builder requires PyQGIS. `--skip-rasters` requires the four existing
review TIFFs and preserves their hashes in the regenerated manifest. Omit that
option when rectifying the rasters from the preserved source inputs. Neither
command fetches an online basemap.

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
not establish a height in metres. A source-state roof-line annotation and its
exact unit conversion also do not establish that dimension for January 1939.
All active review extrusions remain provisional.
Target-date status can only be `inferred_for_1939` or `not_asserted_for_1939`.
The latter must be `comparison_only: true` and `collision: false`. Source-date
labels such as `1919` and `1950-11` are preserved without turning them into a
claim of January 1939 continuity.

### Optional geometry and dimension evidence

The expanded contract carries the following optional fields without promoting
them to historical certainty:

| Field | Meaning and validation |
| --- | --- |
| `geometry_semantics` | Nonempty explanation of what the ring represents: for example, an outer shell, a frontage-region mask or a printed tower-plan region. |
| `source_trace_id`, `parent_trace_id` | Traceability links to the source region and its parent envelope. These are preserved metadata; the validator does not independently prove the correspondence. |
| `provisional_cutoff_segments` | List of `[start_index, end_index]` pairs identifying consecutive edges in the closed `footprint_local_m` ring. Indices must be integers, in range, and consecutive; duplicate segments are rejected. |
| `boundary_note` | Required nonempty explanation when cutoff segments are present. A feature with cutoffs must have `xy_status: inferred` and nonempty `geometry_semantics`. |
| `source_height_annotations` | Source-state dimension records whose values remain separate from `height_m`. Every record must explicitly have `adopted_for_target_date: false`. |
| `comparison_reason` | Explanation of why a feature is hidden, distinguishing source-date evidence from a previous synthetic review option. |

Each height-annotation record has a literal `source_label`, `source_state`,
`scope`, and `target_date_applicability`, plus finite `source_value_ft` and
`converted_m` values. The validator checks positive feet and the conversion
`converted_m = source_value_ft × 0.3048`, to numeric tolerance. It rejects a
record that declares adoption for the target date. This check verifies units
and the explicit separation of claims; it cannot establish the source reading,
building-part identity or historical continuity. An annotation does not
automatically set the extrusion height.

The 6765–6773 frontage mask uses this distinction explicitly. Its north edge
partly follows a pasted-map seam, so it is a disclosed component cutoff and
**not a measured rear wall**. The full deep factory envelope remains hidden.
The bank's octagonal region is a printed plan region interpreted as upper-mass
placement; it is not an authenticated roof footprint at a known elevation.

The GIS exports preserve `geometry_semantics`, `geometry_role`, trace references,
and the nested cutoff/height evidence as JSON-valued text attributes, including
`provisional_cutoff_segments_json` and `source_height_annotations_json`. The
scene stores the native structured values in each complete review record.

## Blender presentation and verification

Visible candidates are in `04_Sanborn_candidate__XY_AND_HEIGHTS_PROVISIONAL`.
Source-date and previous-review comparison shapes are in
`05_Source_and_previous_review_comparisons`, hidden in both viewport and render
by default. Enable that collection for comparison. Its shapes are wire
objects and retain `hide_render`; they are excluded from OBJ export. Retained
Stage 0 boxes keep an explicit `retained_synthetic_stage0` review role.

Every new mesh stores its complete feature record in `review_record_json`, plus
separate source IDs, map-state labels, transformation ID, XY uncertainty,
provisional height, target-date status, geometry semantics, cutoff evidence,
height-annotation evidence, and comparison reason. The build verifies each
transferred vertex within 0.1 mm (a software-transfer tolerance,
**not historical precision**), cap-area preservation, closed-manifold edge use,
metadata round-trip, and unchanged dimensions of retained boxes. If a patch
removes roads, validation requires a collidable visible road below the unchanged
spawn. That geometric check does not establish driving behaviour or Unreal
collision.

The tests exercise changed-base rejection, confusion between local and projected
coordinates, polygon failures, unsupported provenance, source omissions,
comparison-only leakage, missing spawn-road replacements, and byte-preserving
validation. The expanded suite also checks that light-well regions remain open,
cutoffs retain their qualification, source heights preserve units and remain
unadopted for the target, and the active bank hypothesis retains the previous
synthetic boxes for comparison. Run the suite from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

## Current expanded validation - 12 December 2026

The prepared source data were built in QGIS 3.40.6 and Blender 4.3.2. These are
software-transfer and review-output checks; they do not establish exact January
1939 geometry, surveyed dimensions, or Unreal behaviour.

The source set now contains **37 polygons**: 15 from the earlier state and 22
from the revised state. This count includes overlapping source-region
interpretations, such as the bank tower-plan region, and is not a count of 37
independent buildings. Ten building/frontage components are admitted to the
provisional January 1939 candidate. The full southern shop ranges remain
conditional; their refined light-well geometry is comparison evidence.

### QGIS

`tools/build_sanborn_qgis.py` generated an offline project and GeoPackage in
`examples/highland_sanborn_review/`. The default view shows provisional January
1939 candidates over the revised 1950 rasters. Source-date groups, modern
controls/residuals, the original synthetic Stage 0 comparison, and a separate
Toberman parcel-diagnostic group can be toggled independently.

| GeoPackage layer | Features |
| --- | ---: |
| `candidate_1939` | 10 |
| `street_reservations` | 3 |
| `footprints_1919` | 15 |
| `footprints_1950` | 22 |
| `controls` | 29 |
| `residuals` | 58 |
| `stage0_comparison` | 29 |
| `frontage_diagnostics` — optional follow-up | 3 |
| `frontage_residuals` — optional follow-up | 3 |

All nine vector layers reopen with valid, nonempty geometries in EPSG:32611. Every
source field's QVariant type and subtype, all original attribute values, and
the complete geometry WKB were preserved on GeoPackage readback. The four
georeferenced rasters also load in EPSG:32611. The generated project, GeoPackage,
and complete raster directory were copied into a fresh temporary directory and
reopened: all thirteen layers remained valid and resolved entirely beneath that
new directory. Feature counts and field schemas matched. No online basemap is
required.

The two follow-up layers are default-hidden, diagnostic-only observations of
provisional correspondence between modern Toberman-area property boundaries
and mapped walls. Their three points and actual-scale residual vectors remain
separate from the original 29 controls, 58 residual features and bank parcel
diagnostics. They do not change the fitted transformations or establish
historical wall identity. `qgis_report.json` preserves the seven original vector
layer entries in `vector_layers` and the two additions in `followup_vector_layers`.

The QGIS overview was visually inspected. Its scale is in metres and its arrow
indicates grid north. The legend explicitly distinguishes source-state outlines
from January 1939 inference, labels street reservations as distinct from curbs,
and describes positional allowances as working review values rather than
confidence intervals or guaranteed bounds. Disagreement between candidate
outlines and nominal street-reservation guides remains visible; no outline has
been snapped to an assumed curb to conceal that uncertainty. The full execution
record is `qgis_report.json`.

### Blender and preservation of the base

All **36 review extrusions** passed vertex transfer, cap-area preservation,
closed-manifold edge, and evidence-metadata round-trip checks. Maximum recorded
vertex transfer error was approximately 0.00000757 m; that is only Blender's
numeric transfer error, not the precision of the historical reconstruction.
The retained ground and four development boundaries preserve their original
dimensions. All thirteen comparison objects were absent from the portable OBJ
and hidden in the review scene. Their composition is **eleven source-date shells
and two previous synthetic bank boxes**. The complete feature-level record is
`scene_report.json`.

The current patch contains **23 visible features**: ten provisional
building/frontage components, two bank upper-placement segments and eleven
provisional road or sidewalk surfaces. The three additions are the 6765–6773
front region and the two separate Pickwick-group shells. The old two bank upper
rectangles remain invented XY with no map-state claim; they have not been
relabelled as 1950 geometry.

Both active upper bank segments use the same printed corner-tower region. Their
base/upper/continuation stack remains **24/22/6 m**, totaling **52 m**, inherited
as an illustrative comparison height. The 22/6 m split is height segmentation,
not a real crown setback or an assumed uniform floor height. KEY50's later
source-state roof-line annotations of 70, 90 and 183 feet are recorded with
their exact conversions of 21.336, 27.432 and 55.7784 metres, but none is adopted
as January 1939 scene height. Precise building-part and target-date applicability
remain qualified in the evidence records.

The expanded overview and driver images were regenerated and visually inspected.
The intersection remains continuous, the new frontage occupies its intended
gap, and no new gross placement or rendering artifact was observed. The earlier
fix of three abutting road slabs is retained. It does not establish historical
carriageway, curb-return or sidewalk dimensions. Candidate/nominal-reservation
disagreements remain visible without snapping the source traces to synthetic
curbs.

The current review patch SHA-256 is:

```text
6e52dac6b943429825c37f72d69b22487e007e512d143247dc8bc2ca401e8d1c
```

The unchanged canonical JSON SHA-256 is:

```text
3f0223cb4fd44730641f72b3aa261616ea9e9a13b66474b5b305151225a77555
```

The canonical JSON and its Unreal copy remained byte-identical. The original
`transform_validation.json` also remains unchanged; the additional parcel
diagnostics are separate follow-up evidence. All **24 Python tests** passed with
the expanded prepared data. Unreal compilation, gameplay,
collision and packaged execution have not been run for this review patch.

### Initial-checkpoint context

The first checkpoint contained 35 source polygons, seven candidate building
shells, 20 visible features and 13 hidden source-date comparisons: 33 extrusions
in total. Its seven vector layers and four rasters passed an 11-layer portable
QGIS readback, and its 20-test suite passed. Those counts describe the earlier
checkpoint rather than the expanded outputs above. The initial black
intersection artifact was corrected there by splitting Highland into two slabs
abutting the Hollywood slab. The expansion preserves that road arrangement and
adds source-backed hypotheses without promoting the review into playable Stage 0.
