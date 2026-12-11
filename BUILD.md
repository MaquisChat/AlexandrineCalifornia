# California Auto Club — build document

Updated **11 December 2026**. This is the working implementation plan and progress record for the project described in [brainstorm.md](brainstorm.md).

## Current milestone: Stage 0, research and prototype foundations

The user authorized adding this document to GitHub and starting development on 11 December 2026. The source now includes a reproducible GIS/Blender prototype and an Unreal driving harness. **It does not yet include a compiled or playtested Unreal executable.**

### Delivered and checked in this build

- [First-block brief](docs/first_block_brief.md) and [32-task backlog](docs/task_backlog.csv), with explicit completion criteria and honest progress states.
- An active source catalog plus direct inspection notes for H01/H03 and Sanborn sheet 1048 reproductions.
- A canonical [scene definition](data/highland_stage0.json): 29 original road, sidewalk, massing and boundary primitives, with every dimension flagged as invented.
- Python schema/provenance validation and coordinate-conversion tests.
- A PyQGIS generator: valid GeoPackage, portable QGIS project, approximate route layer and explicit coordinate report.
- A Blender generator: editable metric scene, original scale car, OBJ/MTL export, overview/driver renders and dimension report.
- [Unreal C++ source](unreal/README.md): JSON scene loader, kinematic car, input, cameras, HUD and editor setup/package instructions. **Native compile, editor execution and packaging are unverified.**

### Evidence correction

Direct inspection shows that H03 is a close-up of the Hollywood Theatre sign/marquee and adjacent seasonal lighting, not a matching whole-street night view of H01. [Inspection details](research/first_block/highland_source_inspection.md). A broad nighttime reference is still needed for whole-block comparison.

### Gates still open

- Native map sheets 1019 and 1048: resolve revision dates, dimensions and control points.
- Replace synthetic road/building geometry with sourced historic geometry.
- Compile and run the Unreal editor target on the chosen development machine.
- Test controls and collision, then create and run a standalone Development package.
- Research the period car, mission, inhabitants, architecture and required commercial rights.

See [validation results](docs/validation.md) for exactly what was and was not tested. The [README](README.md) contains runnable commands and ready-to-open snapshot files.

## Immediate objective

Produce a standalone test build in which a placeholder car can drive Hollywood/Highland and approximately 100–150 metres east along Hollywood Boulevard. The first historical block should have an inspected evidence packet, documented geographic assumptions, simple building masses, dependable road collision, and a repeatable path from QGIS through Blender into Unreal.

Historical research and the basic driving test should begin in parallel. Full-corridor research, a finished period car, and commercial image licensing are not prerequisites for a technical test made with original simple geometry and assets permitted for that use. Any material actually copied into a build must have an appropriate use basis.

## Starting position before this build

- The main-branch root of MaquisChat/AlexandrineCalifornia contained only `brainstorm.md` before Stage 0 implementation. Its blob SHA was `9d69b7a3a3c1c313af948f44aa5609c8745cc2c8`. This describes only the initial repository state; the implementation below has now been added.
- The saved research notes describe a 1.51 km approximate route from Hollywood/Highland east to Vine, then south to Sunset. The alternative is a 1.89 km itinerary including an approach and a smaller closed loop via Selma/Wilcox; it is not a fully closed 1.89 km circuit.
- The source catalog contains 31 mixed records: archival records, captions, research leads, retrospective studies, later comparison photographs, maps, directory excerpts, coordinate references and rights policies. It is not an inventory of 31 acquired, visually inspected and commercially cleared source assets.
- The GIS geometry uses approximate modern anchors. Wilcox and Selma were manually estimated. No historical raster was georeferenced, and the package was not visually tested in QGIS desktop.
- The Highland photographs H01/H03 are priority acquisition/inspection items. W01's caption was checked but its image was not inspected. A01 is described as an edited oblique aerial, with no verified coverage footprint. M01/M02 were catalog-level map records; the revised Sanborn volume M03 needs sheet-specific date checks. D01 was identified as a directory volume; the seven D02 sample entries are not a full frontage inventory.

Treat the proposed route as the strongest candidate identified so far. The next stage should improve the evidence, rather than interpret the existing recommendation as a completed exhaustive coverage audit.

## Working scope

| Decision | Proposed working default |
| --- | --- |
| Place | Hollywood/Highland intersection and 100–150 m east, then selective expansion toward Vine |
| Date | Circa January 1939; exact day and seasonal decoration state remain provisional |
| Tools | QGIS for source geography, Blender for models, Unreal for the executable |
| Initial platform | Windows PC target from the specification; development host and test hardware must be recorded separately |
| Movement | Car-centred initially; walking and interiors added only if the sample mission requires them |
| First vehicle | Placeholder to test scale, collision and controls; a researched period car follows |
| First scene | One daylight condition; one night comparison after basic geometry and rendering work |
| Performance | Provisional 1080p/60 fps goal from the specification, evaluated on a named test machine |
| Narrative | One short pickup/drive/drop-off or equivalent mission premise that determines necessary interactions |

These are proposals, not new irreversible commitments. Budget, available hours and staffing determine pace. No release date is implied.

## Work packages and handoffs

### 1. Define a buildable first milestone

Write a one-page brief specifying the playable road, visible surroundings, target date assumptions, driver viewpoint, initial platform, input devices, visual test and mission premise. Make an area-of-interest polygon for the first block and a list of visible frontages and landmarks. Record acceptance criteria before commissioning detailed work.

**Output:** first-block brief, area of interest and task list. **Lead:** creative lead with technical lead. **Related tasks:** CAC-001, CAC-019.

### 2. Turn catalog entries into a modeling packet

Acquire permitted reference copies of H01 and H03 and inspect the full frames at useful resolution. Add H02/H04 if they reveal new details. Record source identifiers, actual file dimensions, acquisition terms, attributed dates, date confidence, duplicates/crops and the evidence visible in each image. Preserve originals and mark interpretive crops separately.

Locate the first block's appropriate plan or Sanborn sheet. Read the title, revision history and pasteovers. A 1919–1950 revised volume is not a January 1939 snapshot. Small-scale road maps can establish names and connectivity; obtain larger-scale evidence for curb positions, widths, footprints and important dimensions. Inspect actual directory pages for the frontages in this block and corroborate prominent signs where required.

Build a feature schedule with separate evidence and uncertainty for footprint, height, façade, tenant, sign, material and colour. Do not give an entire building a single confidence rating if its attributes have different support. Every visible gap should have a stated provisional treatment.

**Output:** annotated source images, dated plan evidence, a frontage schedule and an uncertainty register. **Lead:** researcher with GIS specialist. **Related tasks:** CAC-002–007.

### 3. Establish measured geography and a reproducible import

Verify the actual geometry type and units of the available municipal services; an intersection service may supply points rather than street centreline lines. Acquire appropriate control data and record its license and date. Modern data supplies control, not proof of historic road arrangements.

Create a QGIS project with relative paths, source rasters, saved ground-control points, transformation settings and independent check points. Record residuals and the source limitations; a small fitting error alone does not prove historical accuracy. Choose tolerances based on what the evidence can support and what the driving/modeling test requires.

Retain a documented projected coordinate system (the existing draft uses EPSG:32611), specify a local game origin, orientation, scale and elevation convention, and verify export/import with known distances. Do not treat A01's single edited oblique view as an accurate flat map. Use it for observed massing and view comparison unless sufficient controlled evidence supports a more sophisticated reconstruction.

**Output:** QGIS project, checked first-block geometry, control/error report and a small successful QGIS–Blender–Unreal transfer. **Lead:** GIS specialist and technical artist. **Related tasks:** CAC-005–006, CAC-012.

### 4. Prove a playable build immediately

Record available hardware, free working storage and software versions. Select compatible stable versions and the smallest required dependency set. Keep source assets, generated engine caches and distributable builds organized separately. Establish backups and a repeatable build process. The user authorized this build document and initial implementation on 11 December 2026. Routine repository work for that scope can proceed; archive orders and external correspondence remain separate actions.

Start with Unreal's basic vehicle template or an equivalently small setup, a plain road and an intersection. Implement accelerating, braking, steering, cockpit view, pause, reset and keyboard/controller operation. Package and run the executable outside the editor on the intended test machine. Record frame-time, memory and storage baselines.

**Output:** repeatable standalone placeholder-driving test and build instructions. **Lead:** game developer. **Related tasks:** CAC-009–011. This work can proceed while archival material is being acquired.

### 5. Build, drive and finish one representative block

Import first-block roads, curbs, approximate grade and building masses. Check proportions, sightlines, turning space, obstacle placement, collision seams and stable positioning after reimport. Compare selected model views against inspected source photographs and record inferred camera positions instead of treating them as exact.

Once the block drives reliably, finish one landmark frontage and enough ordinary shopfronts to test a reusable architectural method. If art direction remains open, compare realistic and illustrated treatments on the same small scene. Add a night condition using the lighting evidence, while marking uncertain colours and light intensities. Measure research, modeling, integration and correction time separately.

**Output:** first historical driving build, source-view comparisons and measured production time. **Lead:** environment artist and developer, reviewed by researcher. **Related tasks:** CAC-013–016.

### 6. Add the vehicle and smallest complete mission

Choose one period passenger car. Research dimensions, wheelbase, mass, turning circle, visibility, steering, braking and drivetrain information. Keep unknown values explicit. Integrate a cockpit and calibrate a few meaningful driving checks; prioritize normal urban driving before elaborate damage or maintenance simulation.

Implement the sample mission in rough geometry early: starting objective, pickup/interaction, drive, arrival, completion, restart and the minimum required saved state. Use stable location IDs so corrections to buildings do not break mission logic. The specification's eventual 10–20-minute experience will need purposeful interactions, stops or replayable activities; route length alone should not dictate mission duration.

**Output:** a researched vehicle prototype and a complete, testable mission flow. **Lead:** vehicle/game developer with creative lead. **Related tasks:** CAC-017–020.

### 7. Expand only after the first block works

Inspect W01 and the full A01 image before upgrading confidence in Wilcox/Vine coverage. Seek genuinely complementary ground-level views, including both curbs and reverse directions. Extend frontage transcription and plan checks as construction expands.

Choose between the primary open route and the approach-plus-loop alternative after evaluating the gameplay benefit and evidence cost of Selma/Wilcox. Keep the 65 m and 200 m buffers as planning envelopes; revise them around historic parcels, visibility and actual performance needs.

Extend simple road and building geometry across the chosen 1–2 km route before finishing all architecture. Establish period intersections, rails, overhead wires, traffic controls, parking and grades. Add limited vehicle traffic, pedestrians, a supported streetcar segment, sound and day/night presentation. Finish 2–3 landmarks and reusable ordinary frontages. Test route completion, save/load, navigation and performance in packaged builds.

**Output:** a complete 1–2 km vertical slice with a playable mission, documented gaps and external playtest results. **Lead:** small interdisciplinary team. **Related tasks:** CAC-021–030.

### 8. Rights and production planning run alongside development

Use a rights register that distinguishes access terms, reference use, reproduced photographs, textures/derivatives, promotional use and worldwide game distribution. Record the rights holder, evidence for permission or public-domain status, credits, cost, term and restrictions. Draft itemized archive inquiries once intended uses are concrete. Sending correspondence, making purchases and accepting terms are separate actions requiring the appropriate authorization.

The Los Angeles Public Library's current policy requires prior written permission for reuse of its photo collection images. The Huntington states that it does not require permission for material in the public domain or for which it does not own copyright; the researcher remains responsible for identifying holders and necessary permissions. These are institution-specific policies, not blanket clearance of any chosen photograph or generated derivative.

Use only appropriately permitted material in distributed builds. Clarify contractor deliverables, editable source ownership and asset/plugin licenses before major commissioning. Before public release, review the title/branding and any reused advertising, vehicle branding, likenesses or music actually present. Recheck distribution and engine terms at that stage.

Revise the larger budget using measured effort for the first block, ordinary frontages, landmarks and systems. Separate labor, hardware, rights costs and contingency. Make the next investment decision at a tested milestone.

**Output:** rights register, prepared inquiries, build asset manifest, measured production plan and release checklist. **Lead:** producer with qualified specialist input when needed. **Related tasks:** CAC-008, CAC-030–032.

## Milestone acceptance criteria

| Milestone | Completion evidence |
| --- | --- |
| A — technical test | Packaged application runs outside the editor; a user can accelerate, brake, turn, pause and reset; build procedure and test machine recorded |
| B — historical first block | Playable Highland block; source-backed main geometry; all important guesses marked; coordinate transfer and corrected-asset reimport demonstrated; no critical collision failures |
| C — representative finished block | One distinctive frontage plus ordinary surroundings; view comparisons; daylight/night test; measured labor and performance; one small mission flow can be exercised |
| D — route slice | Chosen 1–2 km network; researched player vehicle; bounded street activity; complete mission; packaged external playtest; rights basis recorded for distributed assets |
| E — production decision | Updated scope, staffing, cost and schedule based on observed results and remaining evidence gaps |

## Stop rule for first-block research

Start modeling when the main ground layout has a defensible basis, the principal visible façades have inspected visual support, driving-critical dimensions have evidence or clearly marked provisional values, the date assumptions are explicit and each source has a recorded intended-use status. A reviewer must be able to compare the result against named sources. Hidden rear walls, every tenant and exact paint colours need not be resolved before an internal first-block test. Keep unanswered details simple and traceable.

## Suggested initial work order

This is a sequence, not a promised calendar. With an experienced developer and usable source access, aim to use the first two working weeks to establish the brief, acquire/inspect the first-block sources, validate the development machine, package the placeholder drive and begin first-block georeferencing. Archive delays should shift geometry work without stopping the independent technical test. Next, combine the work into the Highland build, then finish one frontage and evaluate production effort before committing to detailed route expansion.

The user's immediate decisions are the available time/budget, who will do hands-on GIS/art/development, the actual development and target test hardware, and whether the first narrative needs walking. The proposed car-centred scope and existing engine recommendation allow planning to proceed while those details are settled.

## Roles

- Creative/historical lead: scope, date assumptions, narrative, evidence review and art-direction decisions.
- Researcher/GIS specialist: archival acquisition, plan reconciliation, georeferencing, dimensions and uncertainty records.
- Technical environment artist: Blender models, reusable frontages, import consistency, collision and optimization.
- Game developer: vehicle setup, controls, mission state, traffic, packaging and performance.
- Producer/rights support: permissions, contracts, asset provenance, budget and distribution preparation.

One person may fill several roles. The plan does not assume five hires. A bounded first-block commission is a more useful early hiring test than an open-ended city reconstruction contract.

## Source basis

1. [Current project specification](https://github.com/MaquisChat/AlexandrineCalifornia/blob/main/brainstorm.md), read on 11 December 2026; repository root inspected separately.
2. [Initial route audit](research/route_audit_2026-12-10/README.md), preserved as a dated snapshot. The H03 characterization is superseded by direct inspection.
3. [Active source catalog](research/sources.csv) and [first-block inspection](research/first_block/highland_source_inspection.md), including the H03 correction. Source identifiers are stable across revisions.
4. [QGIS Georeferencer documentation](https://docs.qgis.org/3.44/en/docs/user_manual/managing_data_source/georeferencer.html): control points, transformations and output formats.
5. [Unreal Vehicle Template documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/vehicle-template-in-unreal-engine): existing basic vehicle starting point.
6. [Unreal packaging documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project): standalone builds and testing outside the editor.
7. [Los Angeles Public Library ordering and use policy](https://tessa.lapl.org/OrderingUse), checked 11 December 2026.
8. [Huntington Library rights and permissions policy](https://www.huntington.org/library/library-rights-and-permissions), checked 11 December 2026.

Sequencing, owner assignments, acceptance criteria, stopping rules and the initial work order are planning recommendations. They are not vendor quotations, rights clearance, survey certification or evidence that implementation tasks have been completed.
