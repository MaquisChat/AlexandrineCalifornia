# First-block brief — Highland

**12 December review update:** the original Stage 0 brief below remains the
baseline. A separate [Sanborn review](../research/sanborn_highland/README.md)
now provides source-tracked QGIS geometry, independent control results and a
provisional January 1939 scene patch. Its [validation](validation_sanborn_2026-12-12.md)
supersedes the baseline's statement that no historical georeferencing exists;
it does not promote the review geometry into the canonical Unreal scene.

## Purpose

Validate a source-tracked QGIS → Blender → Unreal workflow using one intersection
and approximately 150 m east along Hollywood Boulevard. Stage 0 builds original
simple geometry and a driving harness. It does not claim to reconstruct measured
1939 streets or buildings.

## Working decisions

- Target setting: circa January 1939; exact day and seasonal state unresolved.
- First location: Hollywood/Highland intersection, with short approach sections.
- Initial player: car-centred. Walking and interiors await a demonstrated mission need.
- Technical target: single-player Windows PC; basic keyboard and controller input.
- Prototype vehicle: original box-shaped stand-in, then one researched period car.
- First game interaction: collect a passenger, drive to a destination, stop, complete.
  This is a proposed test mission; narrative and saved state are not implemented yet.
- Tools tested here: Blender 4.3.2, QGIS 3.40.6; Unreal source is not compiled here.
- World units: local metres, projected grid east/north/up; UTM zone 11N origin.
- Unreal transfer: X = 100 × east; Y = −100 × north; Z = 100 × up; yaw = −heading.
- Initial frame-rate goal: 60 fps at 1080p on a named future Windows test machine.
  No performance claim is made from Blender renders or a machine without Unreal.

## Geometry assumptions

`data/highland_stage0.json` is the single editable scene definition. Road width,
curb dimensions, grade, parcel boundaries and building heights are synthetic
development parameters. The bank's presence near the intersection is supported
by H01; the tower boxes are not measured architectural geometry.

The scene contains 29 primitives: ground, three connected road slabs, sidewalks,
ordinary massing boxes, a three-part landmark stand-in, and four invisible test
boundaries. The car is placed south of the Hollywood centre line facing east.
Blender adds a simple original car mesh for scale. The Unreal pawn has its own
original geometric stand-in and deliberately uncalibrated kinematic motion.

## Historical evidence already inspected

- H01: a wide 1937 elevated daytime image; useful for broad relationships.
- H03: a tilted nighttime theatre-sign close-up; useful for sign and seasonal
  lighting details, not the roadway or a matched whole-block night view.
- Sheet 1048 reproductions: south-side block context; their revision history must
  be resolved. Printed continuation indicates sheet 1019 for the north frontage.

See `research/first_block/` for the observations and limitations.

## Acceptance criteria

1. Source scene passes schema, units, source-reference and spawn checks.
2. QGIS exports valid, correctly scaled polygons, a portable project and an
   explicit statement that no historical georeferencing has been completed.
3. Blender creates editable meshes in metres, preserves feature IDs and source
   references, and exports the same dimensions. Both overview and driver views
   are inspectable.
4. Unreal source compiles on the target development machine; setup creates the
   map; the player can drive, turn, brake, reverse, switch view and reset.
5. A packaged executable runs without the editor and its observations are logged.

Criteria 1–3 can be verified in this environment. Criteria 4–5 remain open until
the engine is run. Camera matching, measured geometry, realistic handling,
traffic, mission implementation and final art are later work.

## Next evidence that can change the model

Acquire native map sheets 1019 and 1048 with legible dates and revisions. Establish
usable control points and first-block geometry, then replace the synthetic
parameters one feature at a time. Seek an actual broad nighttime street view if
the first block is to be validated for both day and night.
