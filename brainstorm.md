# California Auto Club — Brainstorm

[Project specification and platform options](#1-project-specification-and-platform-options) · [Should this be built in Blender?](#2-should-this-be-built-in-blender)

## 1. Project specification and platform options

**User**

I would like to design a driving simulator that would use historic map data and historic photos to overlay on contemporary geographic data to create a realistic 3d driving simulator that would accurately recreate the experience of driving around in Los Angeles in the golden age of Hollywood.  I would eventually like to distribute this software online through something like steam and to use it as the basis for a narrative game project that I'm interested in designing.  Can you spec this project, tell me what would be involved, what would be the best platform, and what next steps are necessary in order to create this project? Look at different options for a game platform including mods of existing games and game engines and describe their pros and cons.

**ChatGPT**

[Historic Hollywood Photographs — The Oldest Thoroughfare: Cahuenga ...](https://tse1.mm.bing.net/th/id/OIP.NiRk6I8PSHZH3f1OlR-FFwHaF0?r=0&pid=Api)

**I would build this as a standalone Unreal Engine 5 game, with a historical reconstruction pipeline built around QGIS, Blender, and a source-tracked geographic database.** I would consider BeamNG.drive or Assetto Corsa for a limited driving experiment, but not make a mod the default foundation of a commercial narrative game.

The important distinction is that you are proposing **two connected projects**: a reconstruction of historical Los Angeles, and a game that makes that reconstruction enjoyable to inhabit. Keeping those separate would allow the same city assets to support free driving, your narrative game, and potentially other historical experiences.

There is a particularly relevant precedent: USC reports that *L.A. Noire*’s developers researched its nighttime photographs and the Huntington’s historical street maps, which USC digitized. That supports the archival approach you have in mind—not the idea that you should reuse *L.A. Noire*’s assets. ([libraries.usc.edu](https://libraries.usc.edu/article/city-night))

**The largest production risk is not making a car drive. It is reconstructing enough historically defensible, street-level detail to make the journey convincing.** Contemporary geographic data supplies a coordinate framework; it does not supply the historical city underneath a new texture.

Below is the specification I would start from, assuming a single-player Windows PC release, eventual Steam distribution, and realistic street-level presentation.

### 1. Define the historical world before choosing its size

#### Choose a particular year—and eventually a month

“Golden-age Hollywood” is a strong creative premise but too broad for an implementation specification. Your buildings, cars, business names, theatre marquees, streetcar routes, and road arrangements need to belong to a consistent date.

My provisional recommendation would be **1939 for the initial research and prototype**, unless the narrative specifically needs a later, postwar setting. I would treat that as a working choice, subject to an archive-coverage audit—not commit to it before discovering which streets are best documented.

A 1947 setting is also viable, but would place the project directly alongside *L.A. Noire*, which explicitly recreates that year. Your distinction would need to be the perspective, driving experience, research transparency, or narrative—not simply the period and location. ([rockstargames.com](https://www.rockstargames.com/videos/3rr4o8so))

You should also distinguish three kinds of fidelity:

| Kind of fidelity | What you would be promising |
|---|---|
| **Geographic** | Correct street connections, distances, gradients, building locations, and significant sightlines. |
| **Historical** | Buildings, businesses, vehicles, infrastructure, and activities appropriate to the chosen date, with uncertainty recorded. |
| **Experiential** | Convincing driving, street activity, sound, lighting, navigation, and interactions. |

Photorealistic graphics do not guarantee any of these. Conversely, your earlier interest in a *ligne-claire*/noir treatment could remain compatible with accurate geography and history. I would test an illustrated treatment against realistic rendering on the same block before making a final art-direction decision.

#### Start with a district, not metropolitan Los Angeles

I recommend **true-scale streets within a deliberately limited area**, rather than shrinking the entire city.

A promising first candidate would be a section of Hollywood Boulevard with adjoining side streets. The precise boundaries should follow the evidence: choose the area where maps, aerials, street photographs, and narrative interest overlap.

My proposed **vertical slice**—a small section finished sufficiently to demonstrate the intended game—would be:

| Component | Proposed scope |
|---|---|
| Geography | Approximately 1–2 km of connected, drivable streets, including a loop and several intersections. |
| Buildings | A modular streetscape with 2–3 individually reconstructed landmarks. |
| Player vehicle | One period car with a detailed cockpit and researched handling. |
| Street activity | A small set of period traffic vehicles, pedestrians, and one functioning streetcar segment where historically appropriate. |
| Presentation | One finished daytime condition and one nighttime condition, rather than a complete weather system. |
| Gameplay | Free driving plus a 10–20-minute narrative mission. |
| Controls | Keyboard and controller initially; early testing of steering-wheel input and force feedback. |
| Performance | A proposed target of 60 frames per second at 1080p on a specified test PC. |
| Exclusions | Multiplayer, citywide simulation, comprehensive destruction, unrestricted building interiors, and VR. |

That would demonstrate considerably more than a beautiful fly-through: it would test whether your research can become an inhabited, drivable place.

For a first paid release, I would investigate a **compact network of districts or connected routes**, perhaps initially 5–10 km of meaningful drivable streets. Those are scope proposals, not estimates of what the archives can already support.

### 2. Which game engine is best?

#### Unreal Engine 5: my preferred commercial foundation

Unreal has a useful combination for this project: World Partition for loading large environments in sections, georeferencing tools for coordinate conversion, vehicle systems, and the City Sample as a reference for procedural city construction and population systems. ([dev.epicgames.com](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine))

**Its main advantage here is integration.** You would be assembling a historical-world game inside an engine already designed to combine sophisticated environments, vehicles, characters, and cinematic presentation.

I would use Blueprints for designer-facing mission logic and interactions, with an experienced programmer responsible for the underlying world-import, vehicle, traffic, and persistence systems. That is a proposed division of work—not a suggestion that the project can be assembled entirely from visual scripting.

The disadvantages are production complexity and performance management. I would assume that someone on the team must understand profiling, asset loading, collision, materials, and build packaging. Do not let the visual quality of a sample project stand in for a performance plan.

**City Sample is a reference, not your starting city.** Its procedural workflows and simulation architecture are relevant, but its contemporary buildings and assumptions are not the historical content you need. I would extract lessons and selected systems rather than inherit the entire sample project. ([dev.epicgames.com](https://dev.epicgames.com/documentation/en-us/unreal-engine/city-sample-project-unreal-engine-demonstration))

Similarly, **Chaos Vehicles is a starting point, not a historically calibrated automobile**. You still need to implement and validate the chosen car’s drivetrain, suspension, steering, brakes, and control feel. ([dev.epicgames.com](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-vehicles))

For a conventionally distributed commercial game, Unreal’s standard royalty is 5% on applicable revenue after the first US$1 million in lifetime gross revenue per product, subject to the EULA’s exclusions. Game distribution under that model does not require the separate non-game seat subscription. There is also a conditional reduced-royalty program, but I would budget against the standard terms initially. ([unrealengine.com](https://www.unrealengine.com/en-US/license))

**Verdict:** Best default for the realistic, atmospheric, expandable version of your project.

#### Unity: a strong alternative, particularly with an experienced Unity team

Unity provides vehicle-building components and asynchronous scene loading through Addressables. Those are viable ingredients for a drivable, streamed city, although you would still need to design how the pieces work together. ([docs.unity3d.com](https://docs.unity3d.com/6000.0/Documentation/Manual/wheel-colliders.html))

I would favor Unity over Unreal when the team already has strong Unity experience, or when the visual direction becomes more stylized and the narrative systems are the main attraction. It is not inherently incapable of realistic environments; my preference for Unreal is about this project’s likely production needs.

Its principal disadvantage is that you must be disciplined about assembling a coherent toolchain. Buying a road generator, vehicle controller, traffic package, and dialogue system does not establish that they will cooperate in a large streamed world.

Unity Personal currently has a US$200,000 financial eligibility threshold, with the exact calculation governed by its terms. Unity’s published 2026 Pro price is US$2,310 per seat annually when prepaid. The proposed Runtime Fee was canceled; it should not be included as an ongoing charge in your plan. ([unity.com](https://unity.com/legal/editor-terms-of-service/software))

**Verdict:** A credible second choice. A good Unity technical lead would outweigh a theoretical preference for Unreal.

#### Godot: strongest for independence, but not my default for this specification

Godot is MIT-licensed, permits commercial proprietary games, and avoids engine royalties. That makes it attractive for a long-lived project where control over the technology matters. ([godotengine.org](https://godotengine.org/license/))

However, its built-in `VehicleBody3D` documentation explicitly warns that it is not designed to provide realistic vehicle physics. For your stated simulator ambitions, I would budget for custom or separately integrated vehicle technology rather than rely on that component. ([docs.godotengine.org](https://docs.godotengine.org/en/stable/classes/class_vehiclebody3d.html))

Godot also supports large-world coordinate configurations, but those bring their own setup and performance considerations. An appropriately bounded district would be a more sensible starting point than solving metropolitan-scale precision immediately. ([docs.godotengine.org](https://docs.godotengine.org/fr/stable/tutorials/physics/large_world_coordinates.html))

**Verdict:** Worth considering for a smaller, stylized, technically self-directed project. I would not select it merely to avoid licensing costs while accepting substantially more engineering work.

#### My engine decision rule

**Choose Unreal unless your eventual lead developer has a compelling, demonstrable reason to choose Unity or Godot.** Ask candidates to build the same small test: an imported historical road layout, a functioning intersection, a vehicle, a populated block, and a packaged executable.

Choose based on that result—not screenshots or engine loyalty.

### 3. Could this work as a mod of an existing game?

Yes, but distinguish **distributing an add-on that requires another game** from **selling your own standalone game**. Those are different technical and licensing arrangements.

#### BeamNG.drive

BeamNG is the most interesting modding option for evaluating the driving itself. Its core technology emphasizes real-time vehicle dynamics and damage, and it has documented level-creation tools. ([beamng.gmbh](https://beamng.gmbh/))

**Advantages:** You could concentrate on reconstructing a road environment while testing it inside an established vehicle simulator. This would be particularly useful for gradients, road surfaces, vehicle scale, and the feel of navigating a period streetscape.

**Disadvantages:** Your eventual narrative game would still need its own interaction design, mission presentation, characters, and substantial world behavior. A custom period vehicle is also a serious task, not simply a new body mesh.

For commercial independence, BeamNG.tech offers negotiated licensing inquiries, but its public materials do not establish an off-the-shelf right to release your own Steam game using the technology. That would require a specific agreement. Also review the terms governing uploaded user content before publishing proprietary reconstruction assets. ([documentation.beamng.com](https://documentation.beamng.com/beamng_tech/))

**My use:** An optional, tightly bounded driving experiment—not a second full production.

#### Assetto Corsa

The original Assetto Corsa explicitly supports modding and provides an established simulation environment with steering-wheel support and vehicle-focused physics. ([store.steampowered.com](https://store.steampowered.com/app/244210/Assetto_Corsa/))

**Advantages:** A strong option for a historically reconstructed route whose primary attraction is driving. You can investigate road feel without simultaneously developing an entire vehicle system.

**Disadvantages:** I would regard pedestrians, complex street interactions, branching narrative, and freely explorable interiors as substantial departures from its core use. Building a narrative city would mean working around a racing-oriented host.

A further distinction is necessary now: Assetto Corsa EVO has an SDK, so it should not be dismissed as entirely unmodifiable. But I would validate its particular custom-map and gameplay capabilities rather than assume that the original game’s workflows transfer. The publisher also maintains a commercial-license inquiry route; that is not equivalent to an automatic standalone redistribution license. ([assettocorsa.net](https://www.assettocorsa.net/forum/index.php?threads%2Face-sdk-generic-discussion.83776%2F=))

**My use:** A route-and-car prototype, or a final add-on product only if you intentionally decide that an add-on is the business model.

#### American Truck Simulator

SCS provides an integrated map editor and documented modding tools. ([modding.scssoft.com](https://modding.scssoft.com/wiki/Documentation/Tools/Map_Editor))

**Advantages:** Worth examining for a project centered on deliveries, road travel, and destinations.

**Disadvantages:** You would be adapting a truck-oriented game to period passenger vehicles and replacing much of the visual world. I would expect limited benefit for a character-driven narrative compared with starting in a general-purpose engine.

**My use:** A specialist possibility for a historical delivery game, not the preferred route for this broader concept. Do not assume a map mod grants rights to distribute an independent executable.

#### Grand Theft Auto V / FiveM

The attraction is obvious: an inhabited driving world rather than a bare engine.

The problem is that your project needs **your own historical geography and an independently distributable product**, not simply different cars and buildings within a host’s world. I would expect a large amount of replacement work and ongoing dependence on the host platform.

Rockstar directs modders to its Terms of Service and Creator Platform License Agreement. I would not interpret the existence of a modding community as permission to package Rockstar technology or assets into your own commercial Steam game. ([support.rockstargames.com](https://support.rockstargames.com/articles/5NVOAYjcTomO8v6SX2k76k/pc-single-player-mods))

**My use:** Possibly an isolated interaction experiment. Not the foundation I would recommend financing.

#### L.A. Noire

This is the most relevant experiential reference because it already presents 1947 Los Angeles. ([rockstargames.com](https://www.rockstargames.com/videos/3rr4o8so))

However, I would not plan a commercial project around a supported full-world editor or redistribution rights without explicit confirmation from the rights holders. Its research history is useful; its meshes, textures, characters, and reconstructed geography are not a substitute for independently sourced material.

**My use:** A comparative study. Drive through it critically, noting what feels convincing, what is simplified, and what your project would do differently.

**Overall:** A mod can reduce the cost of answering a narrow question. It does not necessarily reduce the cost of reaching your final product. Preserve independently owned research and source assets so that any prototype remains disposable.

### 4. The historical data sources I would investigate first

Your UCLA connection is particularly useful here: there are relevant resources within the university, not just elsewhere in Los Angeles.

| Source | What it contributes |
|---|---|
| **UCLA Geography’s Spence Air Photos** | Oblique aerial photographs spanning 1918–1971: useful for building massing, roofs, streets, and relationships between structures. ([geog.ucla.edu](https://geog.ucla.edu/air-photos/)) |
| **UCLA’s map resources and Sanborn access guidance** | A route into detailed historical mapping and additional library-held material. ([guides.library.ucla.edu](https://guides.library.ucla.edu/maps/sanborn)) |
| **UCSB FrameFinder and Fairchild aerial surveys** | Searchable aerial coverage. The Fairchild collection is especially relevant to Southern California from the late 1920s through the 1950s. ([library.ucsb.edu](https://www.library.ucsb.edu/geospatial/finding-airphotos)) |
| **USC Digital Library and Huntington-related maps** | Street photographs, nighttime imagery, and historical land-use/street maps. USC identifies these as resources used in researching *L.A. Noire*. ([libraries.usc.edu](https://libraries.usc.edu/article/city-night)) |
| **Los Angeles Public Library’s TESSA** | Street-level photographs, signs, businesses, people, vehicles, and other visual details. Its photo collection has a specific commercial ordering and permissions process. ([tessa.lapl.org](https://tessa.lapl.org/)) |
| **Library of Congress Sanborn maps** | Building-by-building information. The Library identifies its online Sanborn collection as public-domain material, although you must still establish the actual date represented by each sheet. ([libraryofcongress.github.io](https://libraryofcongress.github.io/sanborn-navigator/about.html)) |
| **USGS topoView and 3DEP** | Historical topographic maps for past terrain and infrastructure, plus contemporary elevation data for the geographic framework. USGS states that 3DEP products are available without use restrictions. ([usgs.gov](https://www.usgs.gov/programs/national-geospatial-program/historical-topographic-maps-preserving-past)) |
| **Metro’s historical map archive** | A starting point for reconstructing transit routes rather than treating streetcars as decorative props. ([libraryarchives.metro.net](https://libraryarchives.metro.net/dpgtl/maps/)) |

I would supplement these with directories, newspapers, vehicle manuals, architectural drawings, and dated street footage where available.

**Important limitation:** These are promising collections, not a completed coverage survey. I have not established that every frontage of a particular 1939 route has adequate photographs or commercially usable source material. That is one of the first questions the project must answer.

### 5. How maps and photographs become a drivable 3D world

#### A. Establish a geographic framework

Use QGIS to align historical maps to known coordinates. Its Georeferencer supports control points and transformed raster and vector outputs. ([docs.qgis.org](https://docs.qgis.org/latest/en/docs/user_manual/managing_data_source/georeferencer.html))

The proposed workflow is:

**Historical maps and aerials → georeferenced evidence → historical road/building database → 3D construction → game-ready assets.**

Choose one documented projected coordinate system, consistent units, and a defined local origin for the game. Keep the authoritative geographic coordinates outside the engine; convert them during import. Unreal’s georeferencing tools support transformations between geographic and engine coordinate systems. ([dev.epicgames.com](https://dev.epicgames.com/documentation/en-us/unreal-engine/georeferencing-a-level-in-unreal-engine))

Use stable, independently justified control points. Do not force an old street into alignment with a modern widened or relocated road simply because the modern layer looks more precise.

#### B. Reconstruct historical geography instead of preserving modern mistakes

For each area, determine which contemporary features can be retained and which need replacement.

The reconstruction process should explicitly test road alignments, street widths, intersection shapes, terrain grading, building footprints, transit rights-of-way, and waterfront or river changes. A modern elevation model should be treated as a starting hypothesis wherever historical intervention may have changed the ground.

This is why I would not begin with a blanket “import Los Angeles and make it old” operation.

#### C. Build a source-tracked historical database

Each reconstructed feature should have a persistent identifier and a record resembling:

`feature_id · geometry · valid_from · valid_to · source_ids · confidence · reconstruction_notes · rights_status`

Keep **the date of the depicted feature** separate from **the photograph’s date**, **the map’s survey date**, and **the scan’s upload date**.

I would use three evidence categories: **documented, inferred, and invented**. Ideally, those apply to individual attributes: a building’s footprint might be documented while its paint color is inferred.

This gives you an internal anachronism checker and makes later corrections manageable. It also creates the possibility of an optional player-facing historical commentary mode.

#### D. Generate roads as functional infrastructure

A road needs more than a visible strip of asphalt. I would specify two coordinated representations:

**Physical road:** Surface geometry, gradients, curbs, rails, sidewalks, and smooth collision geometry.

**Traffic network:** Directed lanes, permitted turns, stop positions, crossings, signals, parking, and streetcar interactions.

Generate both from the same underlying road definitions where practical. Otherwise, you risk vehicles following an invisible network that no longer matches the rendered street.

Road collision deserves its own test process: a visually convincing seam between two road sections should not launch the car into the air.

#### E. Build architecture through a hybrid method

I would divide the environment into three production tiers.

**Landmarks** receive individual modeling and close historical review.

**Ordinary street frontages** use modular components—windows, storefronts, cornices, roofs, doors—with building-specific proportions and signage.

**Distant structures** use simplified forms sufficient to preserve the skyline and sightlines.

Procedural tools can help assemble those components. Blender’s Geometry Nodes is designed for procedural workflows, while Unreal’s City Sample demonstrates a more elaborate procedural city pipeline. I would begin with a modest Blender-based system and add specialist procedural software only when measured production needs justify it. ([studio.blender.org](https://studio.blender.org/))

**Do not try to build a universal historical-city generator first.** Make a repeatable method for the particular buildings your first district contains.

#### F. Use photographs intelligently—not as magic 3D input

Maps tell you where things were. Photographs help establish appearance, dimensions, materials, and relationships from particular viewpoints.

Photogrammetry can help when you have enough suitable overlapping images. COLMAP’s documentation emphasizes image coverage and overlap; a handful of unrelated archival photographs is not equivalent to a planned capture session. ([colmap.github.io](https://colmap.github.io/tutorial.html))

A single photograph cannot uniquely establish everything behind its visible façade. Any system producing the unseen rear of the building is making an inference.

I would therefore use conventional editable meshes as the main production representation. Gaussian splatting is valuable for reconstructing and rendering captured views, but the original method is a radiance-field representation—not a complete system for editable buildings, road collision, vehicle interaction, and historical correction. Those needs would have to be addressed separately. ([repo-sam.inria.fr](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/))

AI assistance is worth testing for procedural asset creation and repetitive editing; research systems already explore that approach. But generated details should remain hypotheses until checked against evidence. Preserve untouched archival originals separately from any enhanced or reconstructed image. ([arxiv.org](https://arxiv.org/abs/2508.08228))

### 6. Why I would not base the shipped world on Google Earth

Cesium can bring geospatial content—including Google Photorealistic 3D Tiles—into Unreal. That is technically useful, but **the rendering plugin’s capabilities and the underlying data’s license are separate matters**. ([cesium.com](https://cesium.com/learn/unreal/unreal-photorealistic-3d-tiles/))

Google’s current terms restrict creating derived content from its maps, including tracing certain geographic features and generating building models from imagery. The terms applicable through Cesium also restrict caching and creation of derived content. ([cloud.google.com](https://cloud.google.com/maps-platform/terms))

Consequently, I would not plan to scrape Google Earth, erase contemporary buildings, and ship the altered mesh with the game.

My preferred release architecture would use **locally packaged data and assets with clear redistribution rights**, without a mandatory live mapping connection.

OpenStreetMap is another possible input, but its ODbL attribution and database obligations need deliberate handling. Using OSM does not automatically mean releasing your entire game as open source; the distinction between a produced work and a derivative database matters. ([osmfoundation.org](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines))

Cesium remains an optional geospatial tool. It is not, by itself, a historical reconstruction system or a necessary dependency for a bounded district.

### 7. The driving and narrative systems you actually need

#### Vehicle behavior

For the first car, I would commission a researched specification covering drivetrain, gear ratios, torque delivery, steering range, turning circle, suspension, braking, tires, cockpit visibility, and controls.

Then validate it through repeatable tests: acceleration, braking distance, hill starts, tight turns, curb encounters, and ordinary low-speed maneuvering.

**Aim first for credible period driving, not exhaustive mechanical simulation.** A full damage model or detailed engine-maintenance system is optional unless it serves the narrative.

Keep historically informed vehicle behavior separate from player assistance. Automatic clutch operation, controller steering assistance, and accessible navigation can make the experience approachable without changing the visible period.

Also test steering-wheel input and force feedback early if “simulator” is central to the positioning. Do not discover late that the selected vehicle package feels good only on a controller.

#### An inhabited street

I would prioritize ordinary traffic, pedestrians, parked cars, deliveries, transit, and sound before enlarging the map.

Research should cover everyday commerce and studio work as well as glamorous landmarks. A convincing historical city should not become an uninterrupted parade of celebrities and premieres.

Sound deserves a dedicated allocation: engine and transmission behavior, tires on different surfaces, streetcars, horns, street activity, and interior-versus-exterior acoustics.

#### Narrative architecture

Do not finish an enormous free-driving simulator and only then discover what the story requires.

Build one small mission into the first slice—for example, a pickup, an in-car conversation, a destination change, and an arrival interaction.

I would keep missions separate from geography through stable locations and events such as `PassengerPickedUp`, `PlayerEnteredArea`, and `ConversationFinished`. Save data should preserve mission and character state even when the surrounding city section unloads.

Decide early whether players can leave the car. **Unrestricted walking is a major scope choice:** it changes the required detail of alleys, doors, pedestrians, collision, and interiors. A car-centered game with selected walkable scenes is a useful middle ground.

CARLA is worth studying for traffic and simulation ideas because it is explicitly an autonomous-driving research simulator with vehicle, pedestrian, and signal actors. I would not treat it as a ready-made consumer narrative game framework. ([carla.org](https://carla.org/))

### 8. Team, schedule, and budget

The following are **my planning estimates**, not vendor quotations. They assume paid professional work, a bounded world, existing engine technology, and selective—not citywide—bespoke reconstruction.

| Milestone | Elapsed time from project start | Illustrative cumulative budget |
|---|---:|---:|
| Research feasibility and technical plan | 2–4 weeks | US$5,000–20,000 |
| Drivable prototype with representative art | 2–3 months | US$25,000–75,000 |
| Polished vertical slice | 4–6 months | US$150,000–400,000 |
| Compact commercial game | 18–30 months | Approximately US$1–3 million |

A solo or founder-led project can spend much less cash, particularly with a restrained visual style, but then unpaid labor and elapsed time are doing much of the financing.

As an illustration of the arithmetic—not a claim about market rates—five people over 24 months at an assumed fully loaded US$10,000 per person-month is already **US$1.2 million**, before additional licensing, specialist contractors, marketing, and contingency.

For the initial phase, I would seek a small team combining:

- **You as creative director and historical research lead**, supported by archival/GIS assistance where needed.
- **An experienced technical lead**, responsible for engine architecture, driving, traffic, and builds.
- **A technical environment artist**, responsible for the repeatable map-to-world workflow and modular construction.

Additional environment artists, vehicle specialists, sound, animation, narrative implementation, and quality assurance can join as the slice proves the need.

**My first hire would not be someone promising to generate the entire city with AI.** It would be someone who can take one researched block from source material to a reliable, packaged, drivable build—and show the production time involved.

For a paid budget below roughly US$50,000, I would target an excellent proof of concept rather than promise a broad, realistic historical city.

### 9. Rights and Steam distribution

#### Clear rights while building the source collection

A photograph being old, digitized, or accessible through a university does not establish unrestricted commercial reuse. LAPL, for example, expressly provides a permissions process for commercial uses of its photographs. ([tessa.lapl.org](https://tessa.lapl.org/orderinguse))

Your rights audit should distinguish factual reference from reproducing a photograph inside textures, menus, promotional material, or an archival comparison mode. Also track historic advertisements, trademarks, vehicle branding, celebrity likenesses, and audio as separate clearance questions.

Music needs particular care: the musical composition and a specific recording may have different copyright status, and public-domain rules differ internationally. A worldwide Steam release needs more than a blanket “it is from the 1930s” assumption. ([web.law.duke.edu](https://web.law.duke.edu/cspd/publicdomainday/2026/))

I would obtain specialist IP review before the vertical slice becomes public-facing, and require clear commercial rights and editable source-file delivery in contractor agreements. University access, educational software eligibility, and any grant conditions should also be checked separately from the commercial production.

#### Steam itself is comparatively straightforward

Steam’s published requirements include a US$100 app fee, recoupable after US$1,000 in adjusted gross revenue, onboarding and payment information, store/build review, and timing requirements including a 30-day waiting period and a publicly visible Coming Soon page for at least two weeks. ([partner.steamgames.com](https://partner.steamgames.com/doc/gettingstarted/appfee))

You will also need a truthful content survey. Steam’s current AI section focuses on generated content that ships with the game and is consumed by players, such as artwork, sound, and narrative. ([partner.steamgames.com](https://partner.steamgames.com/doc/gettingstarted/contentsurvey))

I would use private testing or a demo before considering Early Access. Valve explicitly describes Early Access as appropriate for a playable product worth its current price, not simply a future promise. ([partner.steamgames.com](https://partner.steamgames.com/doc/store/earlyaccess))

From the beginning, require version control, backups, reproducible imports, documented engine/plugin versions, and regular packaged builds. The project must work outside its creator’s editor.

### 10. The next 90 days

#### Weeks 1–2: fix the brief and test the archives

Write a short production brief covering the provisional date, target player, degree of driving realism, walking/interior scope, visual direction, and first mission.

Audit two or three possible corridors. Compare evidence coverage, rights clarity, architectural complexity, and narrative usefulness. Produce a map showing **what is documented well enough to build**, not just what would be exciting to include.

#### Weeks 3–6: prove the geographic and driving pipeline

Create a georeferenced road layout, basic terrain, simplified building masses, and a functioning car.

Package the build. Test distances, sightlines, cornering, gradients, controller input, and road collision before investing in detailed facades.

This is also the point for a short Unreal-versus-alternative test if a prospective technical lead proposes another platform.

#### Weeks 7–10: finish one representative block

Choose a block that includes ordinary storefronts, a distinctive building, an intersection, and enough street activity to expose the difficult problems.

Record the actual hours spent researching, modeling, integrating, and correcting it. Match selected in-game viewpoints against source photographs for internal review.

#### Weeks 11–12: test the experience and revise the budget

Add the small narrative mission and conduct external playtests.

The key questions are not merely whether it looks impressive. Does normal driving feel engaging? Does the place feel inhabited? Can players navigate? Do performance and saving remain reliable? Can the next block be built faster without losing historical quality?

The concrete deliverables should be a working executable, source-tracked GIS data, editable 3D assets, a reusable construction method, performance measurements, and a revised production estimate based on actual work.

**The first thing to commission is one historically grounded, playable block—not a complete map of Los Angeles.** Once that block works visually, physically, narratively, and as a repeatable production process, you will have the foundation of the larger project rather than just an attractive demonstration.

---

## 2. Should this be built in Blender?

**User**

should this be built in blender?

**ChatGPT**

**Yes—Blender should be a central part of building California Auto Club.** I would use it to create the historical buildings, vehicles, and street details, then use **Unreal Engine to assemble those assets into the playable driving simulator**.

My earlier recommendation of Unreal was about the software that runs the game. Blender would be the main workshop for creating much of what the player sees. You would use both.

### How I would divide the work

| Part of your project | Recommended tool | What you would do there |
|---|---|---|
| Historical maps and geographic accuracy | **QGIS** | Align old maps with geographic coordinates; record historical street layouts, building footprints, elevations, dates, and sources. |
| Buildings, vehicles, and street objects | **Blender** | Model storefronts, cinemas, apartment buildings, cars, streetcars, lamps, signs, and other physical objects. |
| Reusable architectural components | **Blender, including Geometry Nodes** | Create systems for generating variations of windows, façades, roofs, and other repeated elements. |
| The playable city | **Unreal Engine** | Assemble the environment, manage which areas are loaded, and implement driving, traffic, pedestrians, sound, and lighting. |
| Your narrative game | **Unreal Engine** | Implement conversations, missions, character interactions, saving, menus, and the distributable game. |

This is a supported workflow: Unreal explicitly supports importing models made in Blender. Its World Partition system manages loading and unloading sections of a large environment, while Chaos Vehicles provides a starting point for vehicle physics. Those systems still require project-specific development. ([Importing static meshes](https://dev.epicgames.com/documentation/unreal-engine/importing-static-meshes-using-fbx-in-unreal-engine), [World Partition](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine), [Chaos Vehicles](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-vehicles))

### Where Blender would be especially valuable

#### Reconstructing historical buildings from evidence

Imagine reconstructing a cinema on Hollywood Boulevard. You would establish its footprint and street position from maps, then use photographs to work out the façade, marquee, windows, roofline, and decorative details.

**Blender is where you would turn that evidence into an editable three-dimensional building.** You could compare the model against photographs, correct proportions, and create simpler versions of details that will only be seen from a moving car.

You would then export the model to Unreal. **You would not need to model the same building again in the game engine.** Unreal’s import workflow is specifically designed to bring externally created models into the game. ([Unreal Engine documentation](https://dev.epicgames.com/documentation/unreal-engine/importing-static-meshes-using-fbx-in-unreal-engine))

Neither program establishes historical accuracy automatically. That comes from your research and from recording which details are documented, inferred, or invented.

#### Making a city feasible to produce

I would use Blender to develop a library of reusable components: storefront bays, doors, windows, awnings, roof details, telephone poles, and pavement sections.

Blender’s **Geometry Nodes** can modify and generate geometry through reusable rules, including working with meshes, curves, and instances. For your project, we could use those capabilities to create a façade with a specified width, number of floors, and arrangement of windows, then customize it against the historical evidence. ([Blender manual](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/introduction.html))

That would make ordinary buildings faster to produce while leaving distinctive landmarks available for individual modeling.

#### Bringing geographic data into the modeling process

There is also a relevant add-on called **[BlenderGIS](https://github.com/domlysz/BlenderGIS)**. It supports importing geographic formats including shapefiles, raster imagery, elevation data, and OpenStreetMap data, and can manage a scene’s georeferencing. ([BlenderGIS documentation](https://github.com/domlysz/BlenderGIS))

It could help bring terrain, footprints, and map references into Blender. I would still keep the authoritative historical map and source records in QGIS, with a reproducible process for transferring them into the 3D project. Importing modern geographic data does not resolve which streets or buildings need to be changed for your chosen year.

### Could the entire game be made “in Blender”?

**There are Blender-based ways to do that, but they involve an additional game engine.** Standard Blender’s original built-in game engine was removed in version 2.80. ([Blender release notes](https://developer.blender.org/docs/release_notes/2.80/removed_features/))

Two relevant alternatives are:

| Option | What it offers | My assessment for California Auto Club |
|---|---|---|
| **UPBGE** | A Blender fork that continues the Blender Game Engine approach, with integrated game logic, physics, and standalone executable output. | Worth considering if your developer already knows it well and can demonstrate the required driving and city systems. |
| **Armory3D** | A game engine integrated through a Blender add-on, with scripting, physics, and deployment to desktop and other platforms. | An integrated workflow is attractive, but I would require a representative prototype before choosing it for this project. |

Those capabilities are documented by the projects themselves. ([UPBGE](https://upbge.org/docs/latest/manual/manual/introduction/briefing.html), [Armory3D](https://armory3d.org/engine/))

**My recommendation remains Blender plus Unreal.** For the project you described, I would give more weight to demonstrating reliable driving, a populated environment, world loading, narrative interactions, and packaged builds than to keeping all development inside one application. A developer with substantial UPBGE or Armory experience could make a different case, but should prove it with a working section of your game.

### The main thing to avoid: finishing a beautiful city before testing it as a game

A Blender scene can look excellent in a rendered image while still needing considerable work to function in a driving simulator. I would establish three rules from the beginning:

1. **Test assets in Unreal while they are still rough.** Check scale, visibility from the cockpit, road collision, and performance before adding elaborate detail.

2. **Keep buildings and reusable parts separate.** I would avoid merging a district into one enormous object. Separate assets make historical corrections, reuse, and selective loading easier.

3. **Design materials for the export process.** Blender’s procedural materials and lighting do not all transfer directly. Unreal’s FBX pipeline supports basic materials and selected textures; more elaborate appearances may need to be rebuilt in Unreal or converted into texture images—a process called *baking*. ([FBX Material Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-material-pipeline-in-unreal-engine))

I would also keep geographic placement consistent: the same building should not acquire conflicting positions through independent edits in QGIS, Blender, and Unreal.

### What I would start with

For your first practical milestone, I would make **one small, historically researched street section in Blender and get it drivable in Unreal immediately**:

1. Choose one intersection and a few adjoining buildings, with a specific historical date.
2. Establish the street dimensions and building footprints from the maps.
3. Build simple versions in Blender, with one façade developed far enough to test the visual style.
4. Import them into Unreal and use a placeholder car to drive through the scene.
5. Refine the same assets while testing road surfaces, sightlines, lighting, and performance.

**If you want to begin by making the historical Los Angeles you can see, Blender is a very sensible place to start.** The first milestone should be a small section you can actually drive through, so the reconstruction and the game develop together.
