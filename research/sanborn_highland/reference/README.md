# Independent modern reference data for Highland

Prepared 12 December 2026. This directory contains the independent modern
coordinate references and native-image observations used to assess the Sanborn
placements. Their purpose is to test agreement with another geospatial source.
They do **not** constitute an independent survey of January 1939.

The complete input inventory, exact retained-file sizes and SHA-256 hashes,
source URLs, and derivation notes are in
[`../raw_input_manifest.json`](../raw_input_manifest.json). The numerical review
is in [`../control_method_audit.md`](../control_method_audit.md), with full residual
records in [`../transform_validation.json`](../transform_validation.json).

## Packaged files

| File | Contents and role |
| --- | --- |
| `centerlines.geojson` | Complete 195-feature City street-centerline response for the local bounding box; returned coordinates are longitude/latitude, EPSG:4326. |
| `candidate_controls.geojson` | 56 named intersection-node candidates derived from the City line endpoints and `INT_ID_FROM` / `INT_ID_TO`; original line `OBJECTID` values are preserved. |
| `candidate_controls.csv` | Tabular export of the same 56 candidate coordinates and source feature IDs. |
| `bank_parcels.geojson` | Two unmodified County parcel features selected from a complete 175-feature target-area response: AIN `5547011002` and `5547012001`. |
| `bank_property_controls.geojson` | Ten selected vertices from those two parcels, with corner interpretations and explicit diagnostic-only status. |
| `north_control_pixels.json` | Independent visual observations on the two native sheet-1019 JPEGs: four street-axis checks per edition, three Hollywood exclusions per edition, and three provisional bank-vertex diagnostics for 1950. Includes raw boundary samples, graphic-scale observations and image hashes. |
| `north_control_pixels.csv` | Eleven numeric image/reference pairs: eight street checks across the editions and three 1950 parcel diagnostics. Hollywood exclusions deliberately have no numeric centerline pair. |

The two-parcel extract is the County dataset retained in this package. The
complete 175-feature upstream response was used to select it; its exact request
and response hash are recorded in the manifest. No broad exploratory parcel
response is included. Original service-metadata responses and assessor map scans
are not packaged here; the service URLs and relevant field meanings are recorded
below.

## Sources, queries and coordinate systems

The City source is [Core Street Information, layer 9, Streets
(Centerline)](https://maps.lacity.org/arcgis/rest/services/Core/Street_Information/MapServer/9).
Its native CRS is EPSG:3857 (Esri 102100). The retained response requested
`outSR=4326` for the bounding box longitude -118.345 to -118.330, latitude 34.098
to 34.108. It requested `OBJECTID`, `STNAME`, `STSFX`, `INT_ID_FROM`, `INT_ID_TO`,
`SV_STATUS`, `STREET_DESIGNATION`, and `REMARKS`. The exact encoded request is
preserved in the manifest.

The intersection candidates are assembled from matching endpoint node IDs and
coordinates, combining adjoining street names and preserving the contributing
line OBJECTIDs. No coordinate was inferred by fitting the Sanborn image or
copied from a MapSnap fitted GCP. The City's [GIS and Mapping division
page](https://engineering.lacity.gov/about-us/divisions/gis-and-mapping)
provides institutional context for the centerline and cadastral data.

The County source is [LACounty Parcel, layer
0](https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0).
Its native CRS is also EPSG:3857 (Esri 102100). The complete upstream response
requested EPSG:4326 for longitude -118.3391 to -118.3358, latitude 34.1004 to
34.1034, and fields `OBJECTID`, `AIN`, `SitusAddress`, `YearBuilt1`, `Assr_Map`,
and `SpatialChangeDate`. The retained bank records have OBJECTIDs `1328083`
and `1328091`. They describe current assessor parcels. The County's
[dataset metadata](https://www.arcgis.com/sharing/rest/content/items/4d67b154ae614d219c58535659128e71/info/metadata/metadata.xml?format=default&output=html)
is context for the modern parcel source; it does not establish historical
parcel continuity.

Both services were retrieved on 12 December 2026. The final analysis and GIS
review use **EPSG:32611, WGS 84 / UTM zone 11N, in metres**. Geographic source
coordinates retain their supplied precision for reproducibility. Their decimal
places must not be read as a statement of positional accuracy.

## Reference limitations and feature matching

No quantitative survey-accuracy statement or observation epoch establishing
1939 continuity was found in the service metadata inspected for this work.
`SV_STATUS` is null on the retrieved principal-street records. A modern dedicated
street centerline can differ from the midpoint of pavement, curbs, or a historic
right-of-way. Current parcel vertices can reflect later consolidation,
subdivision, widening or other changes.

McCadden is staggered across Hollywood: `LA_INT_22505` is the **north** arm and
`LA_INT_22508` is the **south** arm. Hawthorn is staggered across Highland:
`LA_INT_22588` is the **east** arm and `LA_INT_22523` the **west** arm. Selma also
has staggered McCadden and Las Palmas arms. Preserve these separate IDs.
Historical Franklin Pl/Las Palmas is `LA_INT_22254`, which the current City data
names Franklin Ave/Las Palmas. It is distinct from the Franklin Avenue crossing
at the top of sheet 1019.

Highland's 70-to-100 ft widening placed 15 ft on each side, according to the
[1936 Brissel court record](https://law.justia.com/cases/california/court-of-appeal/2d/11/700.html).
The [LAPL dedication catalog](https://tessa2.lapl.org/digital/collection/photos/id/36808)
records the October 1937 ceremony. The pre-widening 1919 Highland frontage is
therefore unsuitable as an invariant property-edge control. Symmetric widening
makes centerline continuity a more defensible hypothesis, but does not prove
that every drawn line or modern node has remained fixed. See the separate
[temporal reconciliation](../temporal_reconciliation.md) for the date decisions.

The County reports `YearBuilt1=1928` for 6777 Hollywood, AIN `5547011002`, and
`YearBuilt1=1936` for modern 6778 Hollywood, AIN `5547012001` (the historical bank
at 6780). These fields are corroborating modern attributes. They do not prove
an unchanged outline, resolve start-versus-completion dates, or date a Sanborn
pasteover.

## Native-image observations

Pixel coordinates refer to the **actual downloaded JPEG**, with upper-left
origin, x increasing rightward and y increasing downward. No annotation-resource
rescaling is applied to the stored observations. The north JSON records source
sizes and hashes; its original absolute acquisition paths are informational.
Portable source resolution is `../raw/<sheet>.jpg`, checked against those hashes.
The analysis tools resolve the repository-relative files rather than depending
on the acquisition-machine path.

The four accepted northern controls are the represented street-axis
intersections at Highland/Yucca, McCadden/Yucca, Las Palmas/Yucca, and Franklin
Pl/Las Palmas. Pixels were chosen from opposing drawn frontage/right-of-way
lines before looking at MapSnap predictions or residuals. The independent
reference coordinate was then paired with that image observation. Street labels
and graphic-scale endpoints provide context; a dashed water pipe is not a road
centerline.

The three Hollywood candidates are excluded because sheet 1019 shows only the
north frontage. Their `pixel_xy` is null. The retained frontage marker must not
be treated as the geographic intersection. No 50 ft nominal offset is imposed
to manufacture a centerline. Franklin Pl/Highland is also rejected because its
curving, partially clipped junction does not supply an unambiguous midpoint.

Yucca is printed 60 ft wide, but its represented north-south gap is only about
174-180 px. The graphic-scale readings are approximately 5.91 px/ft for 1919
and 5.83 px/ft for 1950, making that gap approximately 30 ft. Las Palmas' width
in the perpendicular direction is approximately consistent with its 60 ft
label. This is evidence of cartographic street compression: use printed width
evidence with its own temporal qualifications, and do not convert every raster
gap to a real width.

The north street observations have 8-14 px manual reading allowances. These
cover visual placement only, separately from map distortion, historic
correspondence and reference error. The south sheet observations and fixed
four-fit/five-check partition are in
[`../south_control_pixels.json`](../south_control_pixels.json).

Three 1950 First National Bank matches are provisional **vertices on one modern
parcel**, not three independent buildings. The front southwest parcel point is
a virtual intersection of extended frontages across the building chamfer. The
actual chamfer endpoint would be the wrong feature. The rear northwest match is
weaker and remains a candidate. None of the parcel points enters a transform
fit.

## Transform interpretation and review allowances

The [Allmaps projection documentation](https://docs.allmaps.org/packages/project)
states that its renderer and Tile Server use `ProjectedGcpTransformer` with
EPSG:3857 as the default internal fit projection. The [transform
reference](https://docs.allmaps.org/packages/transform) identifies polynomial
order 1 as affine and permits a two-GCP Helmert; [maintainer
explanation](https://github.com/allmaps/allmaps/issues/540) confirms the two-point
case fully specifies the four parameters. Matching those training points is not
independent validation.

The implementation reproduces this **projected-default interpretation**,
including the raster y-axis reflection, then converts predictions to UTM. It
assumes the annotation-declared full resource extent corresponds to the current
JPEG's full extent. MapSnap's declarations are 2-3 px larger. Three retained
LoC `info.json` files agree with their JPEG dimensions; the 1950/1048 info request
failed and no info response is bundled for that sheet. This extent normalization
is an explicit assumption, not a verified resize history or a claim of exact
Allmaps browser rendering.

Some checks lie slightly beyond MapSnap's clipping edge while still on the
same principal map. They test the transformation extension; the rectified
review rasters apply the source masks and exclude the separate 1950 northern
inset. The audit identifies the affected controls.

The north transformations are retained, with their discrepancies visible.
South sheets use four local affine fit controls and five withheld checks.
The **5 m and 10 m values are working review allowances**, not guaranteed error
bounds or confidence intervals. Modern-control agreement does not validate a
January 1939 footprint or any metric height. Every transfer from a dated source
state to January 1939 remains a separate, explicitly provisional decision.
