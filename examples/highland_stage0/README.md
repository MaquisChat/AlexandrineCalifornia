# Highland Stage 0 reference snapshot

Generated 11 December 2026 from `data/highland_stage0.json` with SHA-256:

`3f0223cb4fd44730641f72b3aa261616ea9e9a13b66474b5b305151225a77555`

- `highland_stage0.blend`: editable original geometry, simple materials, scale car
  and inspection cameras. Generated using Blender 4.3.2.
- `highland_stage0.obj` and `.mtl`: portable metre-scale meshes and materials.
- `highland_stage0.qgz` and `.gpkg`: portable QGIS project and its data. Keep these
  two files together. Generated using QGIS 3.40.6.
- `report.json` and `qgis_report.json`: checks from the scene/data generators.

These are small, intentional generated snapshots so a contributor can inspect
the project immediately. Canonical changes belong in the scene definition and
tools. Regenerate `build/highland/`, inspect outputs and update this snapshot and
hash together when intentionally refreshing the example.

Every road/building dimension and exact placement is a synthetic development
value. This is not a measured historic model or a playable executable. Source
references on an object can establish historical existence while its geometry
remains invented. There are no archival image textures.
