# Independent audit of Sanborn control methodology

Audit date: **12 December 2026**. Scope: `tools/sanborn_georef.py`, its input
controls and annotations, and `research/sanborn_highland/transform_validation.json`.
The raster coefficient and mask handling in `tools/build_sanborn_evidence.py`
were also inspected. This audit changed documentation only.

**Finding: no material numerical or fit/check-role error was found.** A read-only
call to `analyze()` exactly reproduced the saved validation JSON after the
annotation-extent and working-allowance wording was clarified. The results are
reproducible agreement checks against modern cartographic references, with the
historic and geometric limitations below.

Audited file hashes:

- `tools/sanborn_georef.py`: `a4a5ac2d795032825b2f97513d0861185f57bc14274f8034d124980c93879b4d`
- `research/sanborn_highland/transform_validation.json`: `ae78849a84e20cc014d9caa91c00441c556dfdf2d16eb62ba55fc93364d84c07`

These identify the copies inspected; later intentional changes require checking
which conclusions remain applicable. Input hashes and exact source URLs are in
[`raw_input_manifest.json`](raw_input_manifest.json). The packaged data are
described in [`reference/README.md`](reference/README.md).

## Residual results

For the original MapSnap interpretation, both south fit and check observations
are independent evaluations of that original placement. Their later roles apply
to the separate local refit. Parcel diagnostics are excluded from this table.
RMS means the square root of the mean squared **two-dimensional radial** error.
All distances are UTM zone 11N metres.

| Source sheet | Original GCP count | Modern reference checks | Original RMS | Original maximum |
| --- | ---: | ---: | ---: | ---: |
| 1919_1019 | 4 | 4 | 2.0119 | 2.8739 |
| 1919_1048 | 4 | 9 | 2.9889 | 5.3774 |
| 1950_1019 | 2 | 4 | 7.3342 | 8.7554 |
| 1950_1048 | 4 | 9 | 2.3228 | 4.3551 |

The adopted north placement is an affine approximation to the original projected
transform. The two southern placements use four fixed outer street-axis controls
for a local affine refit, retaining five other controls as checks.

| Source sheet | Local fit RMS, 4 points | Adopted check count | Adopted check RMS | Adopted check maximum | Working allowance |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1919_1019 | No refit | 4 | 2.0120 | 2.8734 | 5 m |
| 1919_1048 | 0.3753 | 5 | 1.4483 | 2.5012 | 5 m |
| 1950_1019 | No refit | 4 | 7.3353 | 8.7568 | 10 m |
| 1950_1048 | 0.6463 | 5 | 1.3266 | 2.3883 | 5 m |

The 1950 north County diagnostics are **three vertices on one modern bank
parcel**. Original RMS is **2.3500 m**, maximum **2.9421 m**; the adopted affine
approximation yields RMS **2.3491 m**, maximum **2.9418 m**. The very small
original/adopted differences result from the UTM affine approximation. These
are correlated, provisional correspondences and do not establish independent
accuracy over the whole block.

The north 1950 result remains a material limitation: its four northern street
checks have 7.3342 m original RMS and 8.7554 m maximum discrepancy. Local bank
agreement supports continued provisional first-block review. It does not justify
hiding the northern errors, forcing a fit to the checks, or declaring the entire
sheet accurate to the smaller bank residual.

## Numerical and coordinate checks

1. **Reflection-aware Helmert is correct.** The source y coordinate is negated
   before a four-parameter similarity is fitted. The coefficient matrix returned
   to the row-vector application convention applies the reflection exactly once.
   An independent linear-system formulation on synthetic points agreed to about
   1.42 × 10^-14 in output coordinates. The two original 1950/1019 GCPs reproduce
   to about 4.66 × 10^-10 Web Mercator metres after undoing the native-to-declared
   extent normalization. This is an implementation check, not an accuracy check.
2. **Free affine fitting handles the reflection.** An unconstrained affine fit
   to downward image y and projected ground coordinates absorbs the required
   handedness reversal. Adding a second y negation would be incorrect. Both
   southern fit designs have rank 3, sufficient for the affine coefficients.
   The original corner-affine GCP mismatches after projection are below
   0.00005 Web Mercator metres, immaterial here.
3. **Projection and axis order are consistent.** Longitude/latitude enters with
   `always_xy=True`. Original GCPs are fitted in EPSG:3857; predictions and modern
   references are compared in EPSG:32611. Both analysis axes have metre units.
   The analysis does not mistake angular degrees or distorted Web Mercator
   lengths for local ground-metre residuals.
4. **Fits and checks are separated in the code.** No local fit control ID is
   also a withheld control ID. South affine estimates use only rows marked
   `fit`. North controls remain checks. Parcel rows marked
   `diagnostic_only_not_fit` are excluded from all fits and street-check metrics.
   The source observation file records that the south partition was assigned
   before residual computation. Code inspection establishes role separation;
   it cannot independently reconstruct the full chronological digitizing process.
5. **Raster and vector scaling are consistent.** Source traces use native JPEG
   pixels. The declared/native extent ratios affect the original transform once.
   The raster builder subsequently scales coefficients for its half-resolution
   image while preserving the same geographic extent. Its mask vertices are
   scaled from the annotation-declared dimensions into the output raster.
6. **RMS and approximation reporting are correct.** Residual vectors are reduced
   to Euclidean magnitudes, then squared and averaged for RMS. Fit residuals,
   withheld residuals and County diagnostics are separate. A 5 × 5 grid measures
   the small Web Mercator-to-UTM affine approximation; its maximum is separately
   reported rather than being mistaken for georeferencing accuracy.

The [Allmaps projection documentation](https://docs.allmaps.org/packages/project)
specifies `ProjectedGcpTransformer` and EPSG:3857 as the default internal fit
projection for its renderer and Tile Server. The [transform package
reference](https://docs.allmaps.org/packages/transform) distinguishes first-order
polynomial/affine and Helmert models. The [maintainers' two-GCP
explanation](https://github.com/allmaps/allmaps/issues/540) confirms that two
Helmert points fully determine its four parameters. These support the chosen
projected-default interpretation. Exact browser rendering was not independently
replayed or claimed.

## Annotation resource dimensions: explicit assumption

The JPEG dimensions are measured from the retained files. Three saved LoC
`info.json` responses agree with them. The 1950/1048 info request failed with
HTTP 525; its JPEG succeeded and provides the measured raster size. MapSnap's
annotation-declared resource extents are 2-3 px larger than the current JPEGs.

The implementation assumes corresponding full extents: native x is multiplied
by declared width/native width, and native y by declared height/native height
before the annotation transform is applied. The assumption is not evidence of a
particular historical resize operation. Calling the larger values an actual
IIIF canvas size would obscure that uncertainty; the report now correctly uses
`annotation_resource_size`.

| Source sheet | Native JPEG | Annotation resource | Largest normalization effect at evaluated points | UTM affine approximation maximum |
| --- | ---: | ---: | ---: | ---: |
| 1919_1019 | 5709 × 8149 | 5712 × 8152 | 0.1647 m | 0.0035 m |
| 1919_1048 | 5685 × 8150 | 5688 × 8152 | 0.1533 m | 0.0034 m |
| 1950_1019 | 5653 × 8150 | 5656 × 8152 | 0.1541 m | 0.0034 m |
| 1950_1048 | 5642 × 8149 | 5644 × 8152 | 0.1285 m | 0.0034 m |

The normalization sensitivity compares predictions with and without the extent
ratios at the actual evaluated control/diagnostic pixels. Its largest value,
about 0.165 m, is small relative to both the observed 1950 north discrepancy and
the 5/10 m working allowances. It is not a bound on all possible image-lineage
errors. The approximation column is measured on the 5 × 5 grid over the full
native extent; it describes projection approximation only.

## Mask and spatial support

The source clipping polygon separates principal map content from margins and
insets. The review raster builder applies that mask. The separate northern 1950
inset is not georeferenced under the principal panel's transform.

Some controls remain on the same principal map but lie just outside MapSnap's
chosen clipping boundary. Their residuals therefore test the transformation's
extension, rather than pixels within the rendered mask:

| Source sheet | Control | Distance beyond annotation mask, annotation pixels |
| --- | --- | ---: |
| 1919_1048 | `LA_INT_22503`, Hollywood / Las Palmas | 26.9 |
| 1919_1048 | `LA_INT_22528`, Selma / Las Palmas north arm | 72.3 |
| 1950_1019 | `LA_INT_22260`, Yucca / Las Palmas | 107.3 |
| 1950_1019 | `LA_INT_22254`, Franklin Pl / Las Palmas | 118.1 |
| 1950_1048 | `LA_INT_22503`, Hollywood / Las Palmas | 11.2 |
| 1950_1048 | `LA_INT_22524`, Selma / Highland | 17.8 |
| 1950_1048 | `LA_INT_22508`, Hollywood / McCadden south arm | 11.8 |
| 1950_1048 | `LA_INT_22588`, Hawthorn east arm / Highland | 18.0 |

Distances were calculated from the normalized native pick to the nearest segment
of the retained annotation polygon. No 1919 north accepted control lies outside
its mask. A clipping edge is not automatically a limit of the drawn map's
geometric validity, but these boundary qualifications must remain visible.

The northern street sample is spatially limited: three points lie on Yucca and
one farther north at Las Palmas. The County diagnostics supplement the southern
end but concern one bank property. South held-out controls occupy multiple rows
and street arms, although their common source and interpretation can produce
correlated errors. Neither check set validates unrelated insets or extrapolation
far from the tested block.

## Historical, cartographic and uncertainty limits

- **Modern controls are conditional references.** City street nodes and County
  parcels were not reconstructed from a 1939 survey. Independent extraction
  and pixel selection prevent direct reuse of MapSnap's fitted values; they do
  not establish complete independence of all underlying data lineages.
- **A displayed midpoint can be cartographic.** Yucca's printed 60 ft width and
  approximately 30 ft represented gap demonstrate street compression on the
  north sheets. South Selma compression and Highland pasteover ambiguities are
  also flagged. Such effects can bias nearby observations together.
- **Exclusions are necessary evidence decisions.** The missing Hollywood south
  frontage on sheet 1019 prevents a directly observed centerline. The excluded
  candidates have no numeric centerline pair and were not silently replaced by
  water-pipe junctions or a nominal half-width offset.
- **Widening changes feature correspondence.** The pre-widening 1919 Highland
  property edge cannot be assumed fixed after the documented 70-to-100 ft
  change. Symmetric widening helps motivate a centerline continuity assumption;
  it does not certify every drawn edge or modern coordinate.
- **County diagnostics are provisional.** The southwest bank parcel match is a
  virtual frontage intersection across a built chamfer. The rear northwest
  match is weaker. Current parcel vertices are not automatically building
  corners, and the three matches are correlated vertices of one parcel.
- **Picking allowances are descriptive.** Pixel reading allowances are stored
  separately from date, correspondence and reference error. The current affine
  fit uses equal weights; those pixel values are not treated as calibrated
  standard deviations or used to manufacture a confidence interval.
- **Working allowances are judgment for review.** The 5 m and 10 m values are
  neither guaranteed bounds nor statistical confidence intervals. Residuals do
  not quantify the uncertainty of a feature's construction date, a later
  footprint's continuity to January 1939, a metric height, or a curb location.

The adopted approach preserves the original northern placements and their
observed limitations, while the south fits retain genuinely withheld records.
All source-state geometry and transfers to January 1939 remain explicitly
provisional. No audit result supports promoting them to surveyed dimensions.
