# Highland Sanborn evidence and review geometry

Research and build date: **12 December 2026**. Historical target: **January 1939**.
This advances the 11 December synthetic prototype with traced map geometry,
independent control checks, a dated decision register, and a separate review
scene. It is a provisional reconstruction hypothesis, not a surveyed 1939 plan.

## Open the results

- [Illustrated comparison](../../examples/highland_sanborn_review/highland_sanborn_comparison.pdf): eight pages covering the four scans, chronology, control errors, dimensions, GIS and scene previews.
- [QGIS project](../../examples/highland_sanborn_review/highland_sanborn.qgz): keep the adjacent GeoPackage and complete `rasters/` directory together. All eleven layers work offline and use relative paths.
- [Editable Blender review](../../examples/highland_sanborn_review/highland_sanborn_review.blend): visible candidates and a hidden later-state comparison collection.
- [Scene patch](../../data/highland_sanborn_review.json): per-feature provenance and provisional status; bound to the original Stage 0 checksum.
- [Validation](../../docs/validation_sanborn_2026-12-12.md): what was executed, what the errors mean, and what remains unresolved.

The original `data/highland_stage0.json` and its Unreal copy remain unchanged.
The user approved publication and continued expansion on 12 December 2026.
See the [progress plan](../../docs/autonomous_expansion_plan.md) for subsequent work.

## Source identity

| Source ID | Native scan | LOC volume | Transformation adopted for review |
| --- | --- | --- | --- |
| M19N | 1919, sheet 1019, north frontage | `sanborn00656_021` | MapSnap projected affine interpretation |
| M19S | 1919, sheet 1048, south frontage | `sanborn00656_021` | Local affine using four City controls; five withheld |
| M50N | Corrected through November 1950, sheet 1019, main panel | `sanborn00656_059` | MapSnap projected Helmert interpretation; limited provisional use |
| M50S | Corrected through November 1950, sheet 1048 | `sanborn00656_059` | Local affine using four City controls; five withheld |

The [MapSnap California index](https://mapsnap.org/runs/v1.3/states/ca) links the
two volume annotation files. The native scans come from the Library of Congress
[1919 volume](https://www.loc.gov/item/sanborn00656_021/) and
[corrected volume](https://www.loc.gov/item/sanborn00656_059/). The corrected 1019
main panel is `p1019 [1]`. Its boxed Wilcox/Cahuenga/Franklin inset is a different
location and is excluded from the georeferenced raster and all footprint traces.
Margin continuation numbers do not identify the sheet being viewed.

`raw_input_manifest.json` records file hashes, sizes and retrieval URLs.
`raw/` retains the four full JPEGs, selected annotations, full volume annotation
pages, available native image metadata, and widening-photo catalog records.
Three `info.json` requests succeeded; the corrected 1048 metadata request failed,
but its native JPEG was obtained. No dimensions were inferred from the failed
request. `inspection/` contains working crops used to check pixels and labels.

## Transformation method and independent checks

The [Allmaps projected transformer documentation](https://docs.allmaps.org/packages/project)
describes the projected-default convention used to interpret MapSnap's GCPs.
The code fits the declared affine or reflection-aware Helmert transform in
EPSG:3857, then converts predicted positions into **EPSG:32611**, whose units are
metres. Image y increases downwards. Manual picks refer to the native JPEGs.

MapSnap declares source dimensions 2–3 pixels larger than the downloaded rasters.
The three saved LOC `info.json` files agree with the actual JPEG dimensions.
The implementation therefore **assumes corresponding full extents** when
normalizing annotation coordinates to native pixels. It does not claim that a
derivative resize history or the exact Allmaps browser rendering was verified.
The convention changes evaluated positions by at most 0.17 m, much less than the
observed map discrepancies. A grid approximation for the retained northern
transforms adds at most about 0.0035 m; that numerical result is not historical
accuracy.

Modern reference nodes come from the official
[City street-centerline service](https://maps.lacity.org/arcgis/rest/services/Core/Street_Information/MapServer/9).
The north checks were independently picked on Yucca and Franklin Place, away
from the Hollywood GCPs. In the south, four predetermined intersections fit the
local affine, while five additional intersections remain withheld. Staggered
McCadden and Selma approaches retain distinct node IDs. A printed water pipe is
not treated as a road centerline.

| Source state | Original MapSnap checks, RMS / maximum | Adopted withheld checks, RMS / maximum | Adopted placement |
| --- | --- | --- | --- |
| 1919 / 1019 | 4 points: 2.01 / 2.87 m | 4 points: 2.01 / 2.87 m | Original retained |
| 1919 / 1048 | 9 points: 2.99 / 5.38 m | 5 points: 1.45 / 2.50 m | Local affine |
| 1950 / 1019 | 4 points: 7.33 / 8.76 m | 4 points: 7.34 / 8.76 m | Original retained, limited provisional use |
| 1950 / 1048 | 9 points: 2.32 / 4.36 m | 5 points: 1.33 / 2.39 m | Local affine |

The original south statistics use all nine observations because none fitted
MapSnap. The adopted south statistics use only the five withheld points; the
four local fit residuals are reported separately. This is not a comparison of
identical sample sizes. Training residuals are never used as the accuracy claim.

The revised northern sheet's large discrepancy remains visible. Three diagnostic
vertices on **one modern bank parcel** agree more closely, at 2.35 m RMS and
2.94 m maximum, but these are correlated observations with uncertain historical
correspondence. They are neither fitting points nor validation of the entire
frontage. The data come from the official
[County parcel service](https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0).

Some checks lie just beyond MapSnap's clipping mask on the same main map. They
check the transformation's extension, not necessarily a point inside the
rendered raster. The source mask is applied to every review raster. The north
sample is spatially limited; all modern City checks share a reference dataset
and assumptions about historical continuity. They are independent of the fitted
MapSnap points, not statistically independent historical surveys.

The assigned **5 m working review allowance**, or **10 m for revised 1019**, is
an editorial indicator of provisional placement. It is not a confidence interval,
a guaranteed error bound, a cadastral accuracy statement, or permission to resolve
curb positions from these outlines. The metadata retain those qualifications.
See [full results](transform_validation.json) and [independent code audit](control_method_audit.md).

## Dates and dimensions

The [temporal reconciliation](temporal_reconciliation.md) and
[decision register](temporal_decisions.csv) separate existence, geometry and date.
The two maps bracket the target; a 1950 pasteover is not automatically valid for
1939. Conversely, using the 1919 state would omit or misrepresent known changes.

The contemporaneous [Brissel opinion](https://law.justia.com/cases/california/court-of-appeal/2d/11/700.html)
describes Highland widening from 70 to 100 feet. The
[1937 LAPL dedication record](https://tessa2.lapl.org/digital/collection/photos/id/36808)
supports completion before the target. The review uses a nominal **100 ft /
30.48 m reservation**, aligned to modern street axes. It does not establish the
curb-to-curb width. The 1919 70-foot reservation is retained as comparison.

The 1985 [National Register nomination](https://npgallery.nps.gov/GetAsset/236d3254-47ee-4b31-9045-c2999cc465f2)
corroborates the southeast bank's reduction from four stories to one in 1935.
The review therefore uses a low bank mass. It uses the Christie identity, excludes
the later Drake label, and keeps the theatre's deeper rear extent unresolved.
The northeast bank tower's existence is supported by the 1937 H01 photograph;
the exact shell, setbacks and metric height are different questions.

`footprint_dimensions.csv` reports areas and minimum-area enclosing rectangle
dimensions calculated from the traced polygons. These are geometric diagnostics,
not measured facade lengths. Extra decimal places preserve calculation results;
they do not imply comparable historical precision. The illustrated report rounds
dimensions and carries the position allowance alongside them.

## What is included in the GIS and scene

The GeoPackage has 15 earlier-state outlines, 20 later-state outlines, seven
provisional January 1939 candidates, three reservation guides, 29 control records,
58 original/adopted residual vectors, and the 29 original synthetic boxes for
comparison. The four RGBA GeoTIFFs are rectified at 0.2 m pixel spacing. That
sampling interval is not an accuracy claim. Courtyard/envelope simplifications
are stated in the individual trace notes; this is not a complete parcel survey.

Seven building shells are visible in the review scene: First National Bank,
two commercial groups to its east, the southeast bank, Hollywood Theatre,
6740 commercial premises, and Christie Hotel. Two synthetic bank tower setbacks
and eleven road/sidewalk surfaces produce **20 visible patch features**. Thirteen
additional 1950 shells are hidden, noncolliding comparison objects and are
excluded from OBJ export. The original ground and four development boundaries
are retained. The original scale car is presentation geometry.

All metric heights remain stand-ins. The bank's 24/22/6 m stack is inherited from
Stage 0; its two upper footprints are invented fractional setbacks. The 20 m
carriageway and 5.24 m sidewalks are reversible development parameters inside
the nominal reservation. Three abutting road slabs remove coplanar intersection
overlap. No adjustment snaps a historical outline to an invented curb: remaining
disagreement with reservation guides is deliberately visible.

## Reproduce offline

The prepared outputs can be opened directly. To regenerate them, use an
environment with GDAL/OGR, PyProj, NumPy, Pillow, QGIS, ReportLab, Matplotlib,
DejaVu fonts and Blender. This run used QGIS 3.40.6 and Blender 4.3.2 on Linux.
Run these commands from the repository root. Substitute interpreter paths as
appropriate. The report renderer currently expects DejaVu fonts in
`/usr/share/fonts/truetype/dejavu`; adjust `FONT_PATH` if your operating system
stores them elsewhere. No network request is required by these generators.

```bash
/usr/bin/python3 tools/build_sanborn_evidence.py
/usr/bin/python3 tools/build_sanborn_qgis.py
python3 tools/sanborn_scene_contract.py
blender --background --python-exit-code 1 --python tools/build_sanborn_scene.py -- --patch data/highland_sanborn_review.json --output examples/highland_sanborn_review --render --render-driver
/usr/bin/python3 tools/render_sanborn_report.py
python3 -m unittest discover -s tests -v
```

The scene uses local metres, grid east/north/up, at the unchanged origin
(-118.338695, 34.101545), UTM approximately (376517.5105, 3774224.0556).
The patch checks the base SHA-256 before building. It has no automatic route into
the Unreal canonical scene; engine compilation and driving remain untested.

## Credits and source terms

**Map images:** Library of Congress, Geography and Map Division, Sanborn Maps
Collection. The LOC [data documentation](https://data.labs.loc.gov/sanborn/README.html)
states that its online Sanborn collection is public domain. The four retained
scans and analytical crops are credited accordingly; they are not scene textures.

**Georeferencing annotations:** MapSnap and OpenStreetMap contributors. The
retained annotation database carries the
[Open Database License](https://opendatacommons.org/licenses/odbl/1-0/) notice.
Keep its attribution and source records with derived georeferencing data; the
image collection's status does not remove the annotation database's terms.

**Modern controls:** City of Los Angeles street centerlines and Los Angeles
County assessor parcel service, retrieved 12 December 2026. They describe modern
cartographic features, not historical surveys. Photo records are cited as evidence;
LAPL/Huntington photographic pixels are not included in this package.
