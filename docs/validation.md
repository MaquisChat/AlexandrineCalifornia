# Stage 0 validation — 11 December 2026

## Executed

| Area | Result |
| --- | --- |
| Scene contract | Canonical JSON validates against active source IDs; all 29 primitives explicitly use invented geometry |
| Python tests | 10 tests pass: units/handedness, rotated footprint, duplicate IDs, invalid dimensions, off-road spawn, wrong units, unknown sources, unsupported provenance claims and malformed records |
| PyQGIS | 3.40.6 generated the GeoPackage, portable project and overview successfully |
| GIS data | 29 valid polygons, 2 anchor points, 3 inherited approximate route options; polygon areas match their input box dimensions |
| CRS | Model project/layers use EPSG:32611. Earlier route options retain EPSG:4326 and QGIS transforms them for display |
| CRS round trip | Geographic origin converts to UTM and back within floating-point precision. This checks math, not the historical accuracy of the origin |
| QGIS relocation | Copying only `.qgz` and `.gpkg` into a fresh directory preserved all three valid layers and counts; source paths are relative |
| Blender | 4.3.2 generated an editable scene, OBJ/MTL and overview/driver renders |
| Mesh dimensions | All 29 scene primitive mesh dimensions match input; 42 meshes including the original scale car |
| OBJ transfer | 464 vertices; expected metre bounds [-70, -95, -1.1] to [180, 95, 52] |
| Invalid Blender input | A duplicate-ID scene was rejected before output creation with nonzero process exit |
| Research | Public H01/H03 images and sheet 1048 reproductions were visually inspected; observations and limitations recorded |
| Unreal producer portion | Editor Python syntax parsed; isolated scene validation/copy portion accepts the canonical JSON including H01 references and copies identical bytes |

The complete generator command also ran successfully without rendering, to verify
the orchestration and synchronized Unreal JSON. Overview and driver renders were
generated and inspected separately using the documented Blender command.

## Not executed or not established

- Native Unreal compilation or Unreal Header Tool processing.
- The actual Unreal editor map/material setup, input, driving, pause or collision.
- Unreal cooking, packaging, standalone launch or target-machine performance.
- Historical raster georeferencing, measured road widths or verified footprints.
- Photographic camera matching or a whole-street nighttime reconstruction.
- A researched period car, traffic, pedestrians, streetcars, narrative or saving.
- Commercial image/asset clearance.

## Issues found and corrected

1. Direct image inspection disproved H03's earlier description as a wide nighttime
   street view. The active catalog and build brief now restrict it to sign/lighting
   evidence.
2. This Blender build does not include OpenImageDenoise. The renderer now uses CPU
   Cycles with denoising disabled; both requested renders completed.
3. Unreal initially rejected nonempty source IDs, conflicting with H01 existence
   references on synthetic bank boxes. Both producer and runtime source now accept
   string IDs while retaining the explicit synthetic-geometry guard.
4. The scene validator now rejects missing names/notes and wrong container types
   before GIS import, with focused regression coverage.
5. The orchestrator's staging path was reconciled with the actual Unreal project
   directory; the canonical JSON is copied to `unreal/Content/Prototype/`.

## Immediate follow-up

On the selected Unreal workstation, compile the Editor target, run the setup
script, execute the acceptance checks in `unreal/README.md`, then package a
Development build. Record the engine/compiler versions, actual errors, controls,
collision behaviour and frame times here before marking the driving milestone
complete. In parallel, acquire native sheets 1019/1048 and resolve dates and
control points before replacing synthetic dimensions.
