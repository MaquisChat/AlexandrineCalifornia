# Highland expansion validation — 12 December 2026

## Outcome

The initial Sanborn review was published to `main` as
[`a2b7bc3`](https://github.com/MaquisChat/AlexandrineCalifornia/commit/a2b7bc3341a25152ab2fd3e8d83b3de179f0b84b)
following the user's authorization. This next milestone expands the review to
**ten provisional building/frontage components**, with an improved bank tower
placement hypothesis and more faithful source-state comparison outlines.

The original Stage 0 and its Unreal copy remain unchanged. The existing
transformation report and its original controls are also unchanged. No new
finding has been used to lower the 10 m northern working allowance.

## Historical and geometric changes

| Change | Support and remaining limit |
| --- | --- |
| 6765–6773 office/retail front region | NPS building history and City address grouping support pre-target presence. The shallow north boundary is an artificial review cutoff partly following a paste seam; it is not a verified rear wall. |
| McCadden corner and separate 6743 shell | The NPS describes two pre-target buildings and the City inventory supplies their address association. Exact allocation of construction/remodel dates and the full January 1939 configurations remain unresolved. |
| Bank upper placement | The active upper segments follow the printed corner-tower region. Their level assignment is inferred; both segments share the same XY, with no invented new crown setback. |
| Previous bank alternative | The original two fractional rectangular upper masses remain hidden, synthetic comparison objects; they are not relabeled as historical map geometry. |
| Southern light wells | Two and four side-opening notches are preserved in their respective corrected-source comparison shells. Full-range January 1939 admission remains conditional. |
| Hotel transcription | Enlarged native inspection reads HOTEL GLIDDEN, 70 ROOMS. Displays were corrected before the initial publication; legacy `golden` identifiers remain for traceability. |
| Bank source heights | The edition key interprets the source labels as stories/basement and heights in feet to the roof line. Source-state 70′, 90′ and 183′ values are retained with conversions, not adopted as January 1939 elevations. |

Source references and limitations are in the
[expansion evidence report](../research/sanborn_highland/expansion_2026-12-12.md),
[decision table](../research/sanborn_highland/candidate_decisions_expansion.csv),
and [bank follow-up](../research/sanborn_highland/north_frontage_followup.md).
The active bank still uses the inherited **24/22/6 m synthetic stack**, totaling
52 m. That does not claim the printed 183-foot roof-line height was verified for
the target date. All new frontage heights are also unmeasured review parameters.

## Additional independent-source diagnostics

Three unchanged pre-existing Sanborn trace vertices were paired with a fresh
County parcel query along the Toberman frontage. They are diagnostic-only; none
was fitted or substituted for an original control. These modern property matches
remain historically provisional and share one reference lineage.

| Point | East error | North error | Radial error |
| --- | ---: | ---: | ---: |
| Western frontage corner | −0.716 m | −2.741 m | 2.833 m |
| Shared frontage break | +0.062 m | −3.335 m | 3.336 m |
| Eastern corner toward McCadden | −0.157 m | −4.188 m | 4.191 m |

Errors above are prediction minus reference. The three-point RMS is **3.498 m**;
the maximum is **4.191 m**. Their residual lines run prediction → reference,
therefore in the negative direction of the signed errors. The bank parcel's
earlier 2.35 m RMS agreement is not uniform along the frontage. These checks
remain separate from both that bank result and the approximately 7.34 m RMS
northern street checks. No positional correction is justified solely by the
observed shared southward discrepancy.

The exact matrix, inputs, vectors, hashes and statistics are in
[`frontage_diagnostic_results.json`](../research/sanborn_highland/followup/north_frontage/frontage_diagnostic_results.json).
Current assessor property dimensions and the unscaled 1929-attributed plan are
comparative evidence, not substitutes for historical wall measurements.

## Executed verification

| Area | Actual result |
| --- | --- |
| Source polygons | 37 valid outlines/regions: 15 earlier and 22 corrected-state |
| Target-date candidates | 10 building/frontage components; the tower reference region is not an additional ground building |
| Scene | 36 verified extrusions: 23 visible and 13 hidden comparisons |
| Hidden comparisons | 11 source-date shells and 2 superseded synthetic bank boxes; noncolliding and absent from OBJ |
| Retained base | Original ground and four development boundaries preserve their dimensions |
| Mesh transfer | Vertex, cap-area, closed-manifold and full evidence-metadata checks pass |
| Numerical transfer difference | Maximum approximately 0.00000757 m; software transfer precision only |
| QGIS | Nine vector layers and four rasters, all EPSG:32611 |
| GIS preservation | Field types/subtypes, attributes and exact geometry WKB preserved on readback |
| Portability | All 13 layers reopened successfully from a fresh directory using relative local paths |
| Tests | 24 pass; new checks cover cutoff qualification, height-unit/date separation, retained light-well voids and previous bank alternatives |
| Visual inspection | QGIS overview and both Blender views inspected; continuous intersection and no new gross placement/rendering artifact |
| Historical transforms | Original matrix choices, control roles and validation JSON unchanged |
| Unreal | Not imported, compiled, driven or packaged for this review |

The vector layers have counts **10 / 3 / 15 / 22 / 29 / 58 / 29**, followed by
the two optional frontage layers with **3 points / 3 lines**. The original seven
layers retain their roles; the new diagnostic group is hidden by default and
does not pool statistics with the original controls.

The scene patch SHA-256 at this checkpoint is:

```text
6e52dac6b943429825c37f72d69b22487e007e512d143247dc8bc2ca401e8d1c
```

The canonical Stage 0 checksum remains:

```text
3f0223cb4fd44730641f72b3aa261616ea9e9a13b66474b5b305151225a77555
```

Detailed execution records:
[`scene_report.json`](../examples/highland_sanborn_review/scene_report.json),
[`qgis_report.json`](../examples/highland_sanborn_review/qgis_report.json), and
[`evidence_build_manifest.json`](../research/sanborn_highland/evidence_build_manifest.json).

## Next useful work

The strongest new facade evidence is a pair of LAPL photographs cataloged 1938,
showing the Hollywood Theatre pylon, articulated marquee and central box office.
They support a source-informed facade hypothesis; all metric proportions and
projection depths still need explicit provisional parameters. They do not date
the theatre's rear extension.

Higher-precision plan work still needs the actual rear boundary of the 6765–6773
frontage, plans/permits for the full southern shop ranges, and an independent
pre-target survey or dimensioned bank plan. A blocked permit site is recorded
as an access limitation, not evidence that no record exists.
