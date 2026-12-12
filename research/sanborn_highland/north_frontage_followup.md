# North frontage follow-up: bank plan and independent property checks

Prepared **12 December 2026**. This is new research accompanying the completed
Sanborn review. Existing source inputs, transforms, fitting roles, withheld
checks, geometry and scene code are unchanged.

## Result and decision

The formerly inaccessible **909 × 659 px original Commons ground-floor PNG is
now recovered**, with a file hash matching the repository's published checksum.
It supplies useful evidence of the First National Bank's ground-floor arrangement
and chamfer. It has **no exterior dimension labels or graphic scale**, and the
underlying complete 1929 magazine issue has not been recovered. Its attribution
to that publication therefore remains dependent on the repository record.

A newly downloaded official assessor map supplies explicit modern parcel
measurements, and a fresh County GIS query supplies three potential validation
features along the provisional Toberman frontage. These extend the previous
bank-only parcel diagnostics. They remain **pending correspondence review**;
they have not been used to change the transform, reduce its allowance, or absorb
the errors observed at the existing withheld street checks.

The practical improvement is stronger evidence for broad bank shape continuity
and a reproducible next set of frontage checks. There is not yet sufficient
evidence to certify a new absolute bank scale or improve the 1950 north sheet's
reported positional accuracy.

## Recovered 1929-attributed plan

The [Commons record][1] attributes the image to Meyer & Holler and to “Renting a
New Office Building in the Motion Picture Capital,” *Buildings and Building
Management*, volume 29, number 7, 8 April 1929, printed pages 41–45, digital pages
309–313. The original [PNG download][2] succeeded publicly without authentication.
It contains the ground-floor plan, including the public lobby, work areas,
offices and corner entrance. The repository records its United States public-domain status. The exact bytes are retained as
[`commons_ground_plan.png`](followup/north_frontage/commons_ground_plan.png).

- Native Commons crop: **909 × 659 px**, **476,842 bytes**.
- Published SHA-1: `424b040cc2b0b1398d11b99678c1ad0b0e57a57b`; the downloaded file matches.
- Downloaded SHA-256: `ff0a49c294e4135ba06b6f1f848c0c3416622ad9405a81487a490e0eaee2feaf`.
- This is the original-sized **Commons crop**, not a newly obtained full-page
  magazine scan. The original issue's publication statement and surrounding
  article text were not independently inspected in this follow-up.

![Bank plan and Sanborn envelope comparison](followup/north_frontage/bank_shape_comparison.png)

The figure rotates the publication crop 90 degrees clockwise to place its corner
entrance in the same position as the Sanborn southwest chamfer. Orientation is
inferred from that building correspondence; the crop itself has no north arrow.
Both images are scaled uniformly for legibility. Neither is geographically
registered to the other or used to calibrate the existing transformation.

Approximate manual outer-envelope readings give a long-to-short ratio of **1.55**
for the publication crop and **1.53** for the existing 1950 native-pixel trace.
The image reading allowance is about 10 px for the crop; the pre-existing Sanborn
trace records 8 px. Both can reasonably be described as an approximately
**1.5:1 envelope with a similarly proportioned corner cut**. The difference
between those ratios is smaller than the interpretive precision warranted by
the thick outlines, reproduction, and envelope convention.

This is useful corroboration of a broad rectangular bank body and its corner
chamfer before the target date, conditional on the publication attribution. It
does not establish a wall's exact length, a measured tower height, the footprint's
geographic position, or unchanged details through January 1939. The 1929 date
also precedes completion of Highland's widening. Similar shape alone cannot
resolve how a property or building line related to that work.

The source pixels, rough outline, orientation convention and numerical ratios
are recorded in
[`bank_shape_comparison.json`](followup/north_frontage/bank_shape_comparison.json).
No scale was inferred from page DPI or from the apparent size of furniture.

## Official property dimensions: a conditional dimensional reference

The [Los Angeles County Assessor map 5547-011][3] was downloaded from its official
public parcel-map service. The sheet carries a **2014** stamp, revision entries
through 2013, and a 2002 copyright notice. Its printed scale is 1 inch to 50 feet,
but the measurements below are **transcribed line dimensions**, not measurements
of a resized page. The full PDF and a north-up frontage excerpt are retained.

A fresh [County parcel-service][4] query selected AINs `5547011001`,
`5547011002`, `5547011015` and `5547011016`. All four features were returned. The
query, date, exact bytes and hashes are in the acquisition log and follow-up
manifest. Coordinates were requested in EPSG:4326; the geometry-to-dimension
comparison uses EPSG:32611 metres and 0.3048 m/ft. Extra decimals provide a
reproducibility check, not a survey-accuracy claim.

![Official assessor frontage excerpt, rotated north-up](followup/north_frontage/assessor_frontage_excerpt.png)

| Current AIN / situs address | Printed frontage components | Printed total | Current GIS frontage check | Historical use |
| --- | ---: | ---: | ---: | --- |
| `5547011002`, 6777 Hollywood | 43 + 29 ft | **72 ft / 21.95 m** | 71.987 ft | Bank property-frontage diagnostic; current property line is not automatically a historic wall. |
| `5547011001`, 6763 Hollywood | 29 + 58 ft | **87 ft / 26.52 m** | 86.984 ft | Adjacent current parcel; address and parcel extent do not establish a 1939 building identity. |
| `5547011016`, 6755 Hollywood | 74.60 ft | **74.60 ft / 22.74 m** | 74.806 ft | Provisional match to the western Toberman trace component. |
| `5547011015`, 6753 Hollywood | 42.10 + 35.30 ft | **77.40 ft / 23.59 m** | 77.386 ft | Provisional match to the eastern Toberman trace component at McCadden. |

The summed segments follow the frontage extents of the selected present GIS
parcels; they are not all individual labels on a single unbroken survey line.
The map also prints **116 ft / 35.36 m** for the bank's main Highland-side
property segment. The current GIS counterpart is approximately 116.27 ft. The
parcel extends farther north in a narrower portion, so the full parcel is not a
simple 72-by-116-foot rectangle.

These printed dimensions are a useful **modern property reference**, not
independently measured 1929 or 1939 building dimensions. In particular,
116/72 is about **1.61**, whereas the two unscaled building depictions are near
1.5. That difference has not been resolved. Possible causes include a building
not occupying the selected property envelope, interpretation of the correct
boundary, image/pasteover distortion, or later changes. The evidence does not
justify choosing one cause, forcing the bank trace to those dimensions, or
quietly changing its aspect ratio.

The fresh County attributes report 1928 for the bank and 1922 for the two current
Toberman-area parcels. These are modern `YearBuilt1` attributes; they supplement
other dating evidence but do not authenticate an unchanged historic boundary.
The precise extraction and comparisons are in
[`property_dimension_diagnostics.json`](followup/north_frontage/property_dimension_diagnostics.json).

## Three new frontage candidates, separate from existing checks

The candidate image vertices below already existed in
`north_footprints_pixels.json`; this follow-up pairs them with the independently
queried County parcel topology. Their geographic coordinates are parcel-front
vertices, **not street-center intersections**. The final column identifies the
specific historical correspondence still needing confirmation.

| New candidate | Native 1950 JPEG pixel x, y | County longitude, latitude | Required correspondence |
| --- | ---: | --- | --- |
| `NF_TOB_W` | **1780, 7500** | -118.33801761652796, 34.10169138192362 | Western front corner of `n50_toberman_west` coincides with the boundary between current parcels 1001 and 1016. |
| `NF_TOB_M` | **2231, 7511** | -118.33777047320729, 34.10169297982482 | Shared frontage break between the west/east traces coincides with the boundary between current parcels 1016 and 1015. |
| `NF_TOB_E` | **2678, 7527** | -118.33751480778886, 34.10169465598249 | Eastern front corner of `n50_toberman_east` coincides with current parcel 1015's McCadden-side frontage corner. |

The fresh service features are retained in
[`north_frontage_county_parcels.geojson`](followup/north_frontage/north_frontage_county_parcels.geojson).
The three point candidates are in
[`pending_frontage_controls.geojson`](followup/north_frontage/pending_frontage_controls.geojson),
with role `pending_correspondence_review_not_fit`. No original or adopted
georeference residual was used to select or reject these three pairings in this
follow-up. Existing trace vertices are preserved exactly.

All three share a County dataset lineage and adjoining frontage geometry. They
are not three independent surveys, and they lie along one frontage. They could
help evaluate local east-west placement and front-line agreement once accepted;
they would add little independent north-south scale information. They must not
be used as substitutes for the northern Yucca/Franklin checks or as justification
for erasing their errors.

A defensible next step is to check the proposed wall/property coincidences in a
dated frontage photograph, alteration/site plan, or historical parcel map,
then calculate their residuals against the **unchanged** adopted placement as
new validation observations. Any later fit would need a new, declared fit/check
partition and remaining independent tests. No such fit is part of this research.

## Original-publication search and remaining limit

The Commons native file resolves the earlier HTTP 403 obstacle. Recovery of the
underlying magazine issue remains incomplete:

- Internet Archive advanced searches for the exact title and title/identifier
  variants did not locate the issue. Exact response JSON and queries are kept
  in the follow-up directory. This does not prove that no copy exists.
- Google Books exposes other volumes of the journal, but the attempted public
  editions/API requests returned HTTP 429. No 1929 issue or surrounding article
  pages were acquired from Google Books.
- The [Chicago Public Library holdings list][5] explicitly lists 1929 among its
  missing years. The [Prelinger Library holdings list][6] lists 1920 and 1923–24
  for this title, without a 1929 holding. These sources help avoid repeating
  unproductive retrieval leads; neither supplies the requested article.

The full article could contain dimensional text that is absent from the crop.
Until a primary issue or a dimensioned plan is read, the bank plan remains
**unscaled shape evidence**. The existing north-sheet transform, its disclosed
7.3 m-scale northern check discrepancy and 10 m working review allowance remain
unchanged. Exact dimensions, ground-wall continuity and January 1939 transfer
continue to be provisional.

## Retained evidence and scope

All new downloads and derived comparison material are confined to
`followup/north_frontage/`. The original Commons file, source HTML, official
assessor PDF, fresh County GeoJSON, pending point candidates, comparison data,
illustrations and acquisition outcomes are inventoried in
[`followup_manifest.json`](followup/north_frontage/followup_manifest.json).
The assessor source retains its stated copyright notice; this research makes no
blanket licensing claim about that agency map. No original photograph, restricted
magazine scan, account credential, or third-party message was needed or acquired.

### Sources

[1]: https://commons.wikimedia.org/wiki/File:Hollywood_First_National_Building_ground_floor_plan.png
[2]: https://upload.wikimedia.org/wikipedia/commons/a/a7/Hollywood_First_National_Building_ground_floor_plan.png
[3]: https://maps.assessor.lacounty.gov/GeoCortex/Essentials/PAIS/REST/sites/PAIS/Resources/ParcelMap?MapId=5547-011-&f=file
[4]: https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0
[5]: https://www.chipublib.org/fa-newspapers-and-serials-collection/
[6]: https://prelingerlibrary.org/collection/full-list-of-periodicals/


## Appendix: unchanged-transform frontage diagnostics, 12 December 2026

The three candidates above have now been evaluated **after their pairings were
recorded**, using the existing `1950_1019_mapsnap_projected` adopted matrix from
`transform_validation.json`. Native JPEG pixels were applied directly to that
matrix; its annotation-resource normalization was already incorporated. County
longitude/latitude coordinates were converted to EPSG:32611 for the comparison.
No transformation was fitted or adjusted, and no point was rejected.

Signed error means **predicted image location minus County reference**. Negative
north means the image point is placed south of the modern parcel-front vertex.
All values below are metres.

| Candidate | East error | North error | Radial error |
| --- | ---: | ---: | ---: |
| `NF_TOB_W` | -0.716 | -2.741 | 2.833 |
| `NF_TOB_M` | +0.062 | -3.335 | 3.336 |
| `NF_TOB_E` | -0.157 | -4.188 | 4.191 |

For these three points, **radial RMS is 3.498 m and maximum error is 4.191 m**.
The mean error vector is approximately **0.270 m west and 3.421 m south**. The
southward discrepancy increases from the western corner toward McCadden; this
pattern is more informative than a single pooled radial statistic.

The previous bank diagnostics had approximately **2.35 m RMS**, so that closer
agreement does not hold uniformly farther along the frontage. The new points
still show smaller discrepancies than the approximately **7.3 m RMS** at the
northern street checks. This supports a qualified, spatially varying assessment
of the existing first-block placement; it does not establish a corrective shift
or distinguish map distortion from uncertain historical wall/property
correspondence.

These are **diagnostics only**. The three points share one County reference
lineage and two adjoining frontage components, remain subject to provisional
historical correspondence, and lie along one frontage. Their residuals are
reported separately from the correlated bank vertices and the existing withheld
street checks. **The 10 m working review allowance and all existing fit/check
roles remain unchanged.**

Full projected coordinates, vector errors, metrics, unchanged matrix, source
hashes and caveats are in
[`frontage_diagnostic_results.json`](followup/north_frontage/frontage_diagnostic_results.json).
