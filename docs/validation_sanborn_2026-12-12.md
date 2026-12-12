# Sanborn review validation — 12 December 2026

This records the initial review checkpoint, published as
[`a2b7bc3`](https://github.com/MaquisChat/AlexandrineCalifornia/commit/a2b7bc3341a25152ab2fd3e8d83b3de179f0b84b).
The same-day [expansion validation](validation_expansion_2026-12-12.md) records
the current enlarged model and updated output counts. Initial counts below are
retained as a historical execution record; linked generated files follow current main.

## Outcome and scope

The first-block brief and [11 December validation](validation.md) were read
before modifying the prototype. That baseline had 29 invented primitives and no
historical georeferencing. This review adds four independently checked Sanborn
placements, 35 traced source-state outlines, seven provisional target-date
building candidates, an offline QGIS project, and a separate Blender scene.

Base repository commit: `d8423f9a7eb63e205736fd6f03ae7f1e554d3058`.
The review was prepared in a separate local checkout without committing or
pushing. The user subsequently authorized publication and continued expansion
on 12 December 2026. The canonical Stage 0 and Unreal JSON remain byte-identical.

| Verification | Actual result |
| --- | --- |
| Native scans | Four LOC JPEGs, two editions × sheets 1019 and 1048; full-resolution sources and selected MapSnap annotations retained |
| Source identification | Volume `sanborn00656_021` and corrected volume `sanborn00656_059`; sheet numbers checked visually |
| Inset handling | Revised 1019 main-panel mask excludes the off-site Wilcox/Cahuenga/Franklin inset |
| Independent checking | City centerline intersections; three additional correlated vertices on one modern bank parcel used only as diagnostics |
| Local south fitting | Four fit controls per sheet; five additional controls withheld from each fit |
| Geometric validity | All 35 source outlines are valid, nonempty polygons before export |
| QGIS | 3.40.6; seven vector layers and four raster layers; EPSG:32611 |
| GIS readback | Feature counts, field types/subtypes, original attributes and exact geometry WKB preserved |
| Project portability | Project, GeoPackage and raster folder copied to a fresh directory; all eleven layers reopened using local relative paths |
| Blender | 4.3.2; visible source-traced candidates, hidden comparison collection, OBJ/MTL, overview and driver previews |
| Transfer checks | Vertex coordinates, cap area, closed-manifold edges and complete evidence metadata checked for each extrusion |
| Base preservation | Original ground and four development boundaries retained; original Stage 0 and Unreal source bytes unchanged |
| Python tests | Twenty tests pass, including ten new review-patch contract cases |
| Unreal | Not compiled, imported, packaged or playtested for this patch |

The detailed machine records are
[`transform_validation.json`](../research/sanborn_highland/transform_validation.json),
[`qgis_report.json`](../examples/highland_sanborn_review/qgis_report.json), and
[`scene_report.json`](../examples/highland_sanborn_review/scene_report.json).
The [scene-contract documentation](sanborn_scene_patch.md) explains software tests
and interpretation of the tolerances.

## Control results

| Sheet | Original check count | Original RMS / max | Adopted held-out count | Adopted RMS / max |
| --- | ---: | --- | ---: | --- |
| 1919 / 1019 | 4 | 2.01 / 2.87 m | 4 | 2.01 / 2.87 m |
| 1919 / 1048 | 9 | 2.99 / 5.38 m | 5 | 1.45 / 2.50 m |
| 1950 / 1019 | 4 | 7.33 / 8.76 m | 4 | 7.34 / 8.76 m |
| 1950 / 1048 | 9 | 2.32 / 4.36 m | 5 | 1.33 / 2.39 m |

The south placement is a new affine fit to four official City intersections.
The north retains the MapSnap projected interpretation, approximated in UTM for
the raster export. The revised northern sheet is unsuitable for precise whole-
sheet footprint placement on this evidence; it remains a clearly provisional
source-state hypothesis. The 1950 bank parcel diagnostics are closer at 2.35 m
RMS / 2.94 m maximum, but their shared parcel and uncertain historical identity
prevent treating them as a whole-block accuracy certification.

The original and adopted south columns have different sample counts: none of
these nine points fitted MapSnap, while four fit the new local transform. Fit
RMS values of 0.38 m (1919) and 0.65 m (1950) are **not** reported as independent
accuracy. Individual residual vectors and point roles are preserved for review.

An independent numerical audit reproduced the saved analysis and checked image
handedness, affine rank, projected axes/units, fit/check separation, normalization,
and RMS calculation. No material numerical error was found. See the
[audit](../research/sanborn_highland/control_method_audit.md).

## Limits that affect interpretation

- **Modern controls:** These show agreement with modern City/County geometry,
  under historical-continuity assumptions. They are not surveyed 1939 control.
  The five held-out south points share one reference dataset; the north sample
  is concentrated on Yucca plus one point farther north.
- **Map drafting:** Yucca's drawn gap is substantially compressed relative to
  its printed 60-foot width and the graphic scale. Other street gaps and
  pasteovers are inconsistent. Printed dimensions, image gaps and curb geometry
  cannot be treated as interchangeable.
- **Resource dimensions:** MapSnap's declared resource is 2–3 pixels larger than
  the native JPEG. Full extents are assumed to correspond; available LOC image
  metadata agree with the JPEG. The assumption changes evaluated positions by
  less than 0.17 m and cannot explain the northern discrepancy.
- **Masks:** Several checks lie just outside the rendering mask on the same
  principal map. They diagnose the transform's extension. The off-site inset
  is excluded, not stretched into this block.
- **Allowances:** Per-feature 5 m / 10 m values are working review allowances,
  neither guaranteed bounds nor statistical confidence intervals. Raster spacing
  and floating-point precision do not establish historical accuracy.
- **Geometry/date:** A traced 1950 footprint does not establish its complete
  January 1939 extent. Candidate-building identity has separate corroboration;
  precise outlines, rear additions and relationships to neighboring shells remain
  provisional. The source-state layers are retained separately.
- **Dimensions:** Heights, tower setbacks, curb positions, sidewalk division,
  grade, corner returns, interior courts and entrances are not established.
  Simplified envelopes and temporary extrusions are identified feature by feature.

## Historically material decisions

The [temporal report](../research/sanborn_highland/temporal_reconciliation.md)
records source references and the associated [decision register](../research/sanborn_highland/temporal_decisions.csv).
It supports Highland's nominal 100-foot reservation before the target, based on
a 1936 court record and the 1937 widening dedication. It replaces the obsolete
four-story southeast corner with a low bank, following the documented 1935
conversion. It uses Christie as the target hotel identity, excludes the later
Drake label, and leaves the theatre's deeper rear footprint undated. The first
two map states are never labeled as January 1939 surveys.

## Review-scene checks and corrections

The final patch contains seven traced building shells, two explicitly synthetic
bank tower setbacks, and eleven road/sidewalk surfaces: twenty visible features.
Thirteen other revised-map shells remain hidden, noncolliding comparisons and
are absent from OBJ export. Five original ground/boundary primitives remain.

An initial preview exposed two overlapping coplanar road slabs at the
intersection. The final generator uses three abutting road polygons at the same
level. This removes the render artifact without changing historical building
outlines. Candidate outlines are not snapped to the provisional roadway:
disagreements with nominal reservation guides remain visible for review.

The unchanged source checksum is
`3f0223cb4fd44730641f72b3aa261616ea9e9a13b66474b5b305151225a77555`.
The scene patch refuses a changed base checksum. It preserves the local metre
coordinate frame and has no automatic promotion into Unreal.

## Highest-value next evidence

1. Obtain a survey, widening assessment plan or legible pre/post-widening bank
   plan with stable dimensions near Hollywood. Use it to resolve the northern
   frontage before reducing the 10 m allowance.
2. Date the theatre rear extension and identify the limits of each commercial
   component from plans, permits or additional photographs.
3. Establish actual curb-to-curb width, corner returns and grades independently
   of the Sanborn street reservation.
4. Interpret each story/height annotation against period architectural evidence
   before replacing any metre-based extrusion height.
5. After a reviewed geometry decision, implement an explicit Unreal polygon
   import/scene promotion and run native collision, driving and packaging checks.

These are research and integration gates for higher precision. They do not
prevent opening, comparing and reviewing the delivered GIS and Blender package.
