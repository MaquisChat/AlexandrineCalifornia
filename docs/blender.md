# Blender blockout

The scene builder creates an original Stage 0 modeling experiment from `data/highland_stage0.json`. Every road width, building box, elevation, colour and camera position is provisional. The bank-shaped mass is a landmark stand-in, not a reconstructed or measured model of the First National Bank. No archival photograph pixels or third-party meshes are embedded.

## Generate the scene

From the repository root, with Blender installed:

```sh
blender --background --threads 4 --python-exit-code 1 --python tools/blender_blockout.py -- --input data/highland_stage0.json --output build/highland --render --render-driver
```

The script uses Blender's bundled Python, not the Python interpreter used by the data tools. On macOS, replace `blender` with the application binary if it is not on PATH, for example `/Applications/Blender.app/Contents/MacOS/Blender`. Adjust the path for the actual installation. On Windows use the full Blender executable path or add it to PATH.

The output directory contains:

| File | Purpose |
| --- | --- |
| `highland_stage0.blend` | Editable scene, with named primitive geometry, metric units, source references and uncertainty properties |
| `highland_stage0.obj` | Original geometry exported in metres, with X east, Y north and Z up |
| `highland_stage0.mtl` | Simple material colours for the OBJ export |
| `render.png` | Synthetic overview, marked as unverified Stage 0 geometry |
| `driver.png` | Synthetic driver-view scale check; generated only with `--render-driver` |
| `report.json` | Input SHA-256, Blender version, counts, dimension checks, and generated filenames |

The `.blend` file contains a dedicated generated scene and collections for scene geometry, an original scale car, and cameras/lights. This avoids deleting unrelated scenes or data from the Blender session. For a clean standalone output, run the documented background command from a fresh Blender process. The generated scene is the active scene on save.

Each source primitive retains `feature_id`, `display_name`, `kind`, `geometry_status`, `source_ids_json`, `collision_requested`, input centre and input dimensions as object custom properties. Boundary objects remain in the data/export but are wireframe objects in Blender and are hidden from renders. Their collision flag is metadata; Blender rigid-body physics is not being simulated.

The scale car is original cube-and-cylinder geometry for visual scale only. It represents no researched period model. Its wheels are placed at road level using the selected spawn height. The overview and driver cameras are inspection cameras, not recovered archival camera poses. Rendered colours, sunlight and shadows do not establish historical appearance.

## Safety and reproducibility

- `--python-exit-code 1` makes a Python failure return a failing process status, which is essential in automated builds.
- JSON is data, never executed. The builder rejects missing required fields, duplicate IDs, non-finite coordinates, invalid colours and non-positive dimensions.
- Geometry uses deterministic input coordinates and dimensions; the report identifies the exact source JSON by SHA-256. Binary `.blend` files are not promised to be byte-identical between saves or Blender versions.
- Generated files replace the same filenames in the specified output directory. Blender may retain a `.blend1` backup on later saves.
- The builder checks each primitive's local mesh dimensions against its input dimensions. This catches unit-transfer errors before the report is written.
- OBJ is an interchange mesh, not a historical-evidence database. Preserve the JSON and report alongside it; custom Blender properties are not expected to survive arbitrary OBJ importers.
- Archival source files and private rights correspondence should be kept outside public generated exports.

## Validation in this environment

The initial implementation targets Blender 4.3.2, which is installed in the build environment. The generated scene, OBJ export, CPU rendering and dimension checks are exercised using the command above. The build document records the actual completed checks and their limitations.

This task does not validate Unreal compilation, vehicle dynamics, historical map alignment or historical building dimensions. Those are separate milestones.

## References

- [Blender command-line rendering](https://docs.blender.org/manual/en/latest/advanced/command_line/render.html)
- [Blender OBJ import/export](https://docs.blender.org/manual/en/latest/files/import_export/obj.html)
- [Blender custom properties](https://docs.blender.org/manual/en/latest/files/custom_properties.html)
