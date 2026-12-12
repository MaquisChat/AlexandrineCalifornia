# Highland frontage expansion: January 1939 evidence decisions

Research date: **12 December 2026**. Target state: **January 1939**. This note follows the first Sanborn review and accompanies `candidate_decisions_expansion.csv` and the separately prepared `expansion_geometry_proposals.json`. It changes no transform, existing pixel trace, scene, or QGIS layer.

## Result

**Three northern components are ready for a further, explicitly provisional scene review:** the front region at **6765–6773 Hollywood Boulevard**, the **McCadden corner at 6745–6747**, and the separate **6743 retail shell**. Their building histories precede the target; their precise corrected-map configurations remain hypotheses transferred from the volume corrected through 1950. The first component is a frontage-region mask, with an artificial rear cutoff, rather than an authenticated complete footprint.

The southern shops have useful pre-target dates at **6768** and **6758**, but those representative addresses do not independently date every bay or rear wall in their larger map envelopes. Keep the full ranges conditional. The refined source polygons should preserve the two light wells at 6762–6756 and the four notches in the 6738–6728 envelope, regardless of a later decision about scene visibility.

New inspection also resolves the meaning of the bank's printed story and height annotations. The corrected volume's own key identifies story/basement notation and heights to the roof line. This supports attributed **source-state** height values; it does not prove their applicability to January 1939. The bank's recovered 1929-attributed plan remains unscaled shape evidence, as explained in [north_frontage_followup.md](north_frontage_followup.md).

## Correction to the earlier hotel transcription

The native earlier sheet 1048 label reads **HOTEL GLIDDEN**, followed by **70 ROOMS**. The earlier memo/PDF transcription **Gladden** was wrong. The legacy IDs `s19_golden_hotel_envelope` and `s50_hotel_golden_envelope` also contain an incorrect name. Preserve such IDs if necessary for provenance, while correcting displayed labels and captions.

For the target scene, use **6738–6728 office/store envelope** until the January 1939 name and use are independently resolved. The earlier label is evidence of the mapped earlier state, not proof that the Glidden name still applied in 1939. The modern City resource list assigns 6728, 6730, 6732, 6734, 6736 and 6738 to Christie Hotel; that retrospective association does not date a change of name or use.[S01][S03]

## Evidence and inference must remain separate

The NPS nomination is an institutional architectural inventory prepared in 1985. It supplies retrospective building dates and descriptions, not contemporary January 1939 plans. The City address appendix helps connect representative inventory addresses to broader property groups. Its resource names are not automatically historical tenant names. The LAPL images are contemporary visual evidence, while their accompanying historical descriptions are later catalog statements.

A defensible candidate can therefore combine: a pre-target building-history record; a matched location or address range; a source-traced outline; and an explicit assumption that the later configuration is a useful proxy. It must not collapse those four things into a claim that a 1939 survey has been found. Similar outlines in the two Sanborn states are useful bracketing evidence, but do not prove uninterrupted survival or unchanged interiors.

The current georeferencing limits remain in force. The northern corrected sheet retains its original MapSnap placement and the disclosed northern-check drift of about 7.3 m RMS. Its **10 m working review allowance** is neither a statistical interval nor a guaranteed bound. The southern locally checked placement retains its **5 m working review allowance** under the same qualification. No new chronology finding reduces those values. Pixel masks and traced shapes must remain inspectable without snapping them to synthetic curbs.

## Candidate decisions

| Component / proposed ID | Verified evidence | January 1939 decision | Limit that must travel with the component |
| --- | --- | --- | --- |
| `n50_frontage_6765_6773_region` | NPS item 38: 6765 office/retail building, 1928. City appendix groups 6765–6773 under its later museum identity.[S02][S03] | Admit a provisional frontage-region mass. Use a neutral office/retail label. | The north edge partly follows a paste/seam boundary. It is a review cutoff, not an authenticated back wall. The deep corset-factory parent is not dated by this evidence. |
| `n50_mccadden_east_corner` | NPS item 35 describes two buildings at 6743 with dates 1917/1925/1936. City list connects 6743/6745/6747 and 1704–1712 McCadden.[S02][S03] | Admit as one of two separate provisional components in the Pickwick-associated group. | Exact assignment of each date to each shell is unresolved. Preserve the rear recess. |
| `n50_store_6743` | Same two-building inventory and address association. LAPL catalog for a 1972 photograph states that the Hollywood store opened in 1938.[S02][S03][S04] | Admit a separate retail shell; Pickwick is a catalog-supported tenant hypothesis. | The 1972 photo is not a 1938 view. The exact opening date, 1939 tenant partition and signage are unverified. |
| `s50_west_shops` / 6776–6768 | NPS item 60: Stores at 6768, 1914/1921; its then-current facade was a 1950s alteration.[S02] | Retain full-range conditional status. A narrowly address-linked frontage hypothesis could be considered separately. | The single-address entry does not date the whole range. Do not reproduce the described later facade for 1939. |
| `s50_middle_shops_lightwells` / 6762–6756 | NPS item 62: Stores at 6758, 1914/1932.[S02] | Source-geometry refinement is ready; full-range temporal admission remains conditional. | The representative address does not establish every bay. Preserve both mapped light-well voids. |
| `s50_office_store_6738_6728_notched` | Earlier Glidden label, related later outer envelope, and modern Christie association.[S01][S03] | Refine the comparison geometry; keep full target-state admission pending. | Neither map label nor modern resource name settles 1939 tenancy. Preserve all four notches. |
| `s50_stores_6754` / 6754–6750 | Related map envelopes, but no new exact-range chronology. NPS item 63 describes 6752's later complex as 1979.[S01][S02] | Keep source-state comparison only. | Do not import that modern courtyard configuration into the target. |
| Remaining north frontage east of 6743 | Some earlier counterparts exist, but no sufficiently specific new date-to-outline match in this pass.[S01] | Keep hidden source-state context until each building is researched. | A general district date does not date each store or rear addition. |

### North frontage identity

The later name **Hollywood Wax Museum** is an address-matching device, not a target-date label. The City's entertainment context places the Embassy Club at **6773 Hollywood Boulevard** among the district's entertainment venues. It does not give a precise opening/closing interval in the inspected passage, so this pass does not assign an Embassy Club tenant model or January 1939 sign.[S05]

The 6765–6773 source-region bounds are approximately native **x1290–1775, y7236–7499** on corrected sheet 1019. The scene proposal records the actual polygon. Its shallow extent is deliberately a limited reconstruction region. A solid model should expose the cutoff in metadata and review materials, and the full `n50_intermediate_factory_stores` outline should stay available as a separate later-state comparison.

For Pickwick, the two-building statement is useful because it supports keeping the McCadden corner and the eastern store as separate components. It does not establish the 1939 internal connection or a common rear wall. The three historical dates in the nomination are not assigned to individual rings in this pass. Generic retail massing is supportable before a detailed tenant facade is designed.

### Southern scope

The dates at 6768 and 6758 establish useful pre-target building-history anchors. The source traces cover wider address ranges, however, and modern address rows do not identify construction-phase boundaries. A permit or contemporary oblique photograph that identifies the contiguous range would resolve a real remaining question. Merely repeating the same single-address entry in another inventory would not.

The two light wells in the middle-shop source and four notches in the older hotel block are visible cartographic features. Retaining their voids improves faithfulness to the later source state without making any new claim about the target date. The new concave rings are preferable to an extrusion that fills them, but should remain comparison geometry until their temporal scope is cleared.

## Hollywood Theatre: dated facade evidence, unresolved rear extension

Two LAPL records dated **1938** were retrieved with their catalog JSON and photographic images for inspection:

| Record | Institutional description / identifier | What the image can support |
| --- | --- | --- |
| LAPL `photos/87025` | *Marquee at night, Hollywood Theatre*, order **00014704**, Legacy Collection, accession C-2 (103) 4x5.[S06] | Vertical HOLLYWOOD pylon, ornamental neon marquee, recessed entrance/box-office composition and adjacent shop edges. |
| LAPL `photos/108558` | *Marquee at Hollywood Theatre*, order **00063858**, Security Pacific collection, accession A-008-931 4x5; identifies **6764 Hollywood Boulevard**.[S07] | A complementary view of the same facade and marquee, central box office, entrance arrangement and streetcar tracks. |

The records display *Merrily We Live* and *Romance in the Dark*. The catalog's photo date is sufficient for the present chronology; this note does not independently date the exposure from the films' release calendars. The City address appendix groups **6764 and 6766** with Hollywood Theater, providing a documented explanation for the differing representative address in NPS item 61.[S03]

There is a historical-description conflict: the NPS nomination gives a **1933** facade remodel, while the LAPL catalog attributes a further remodel to **S. Charles Lee in 1936**, and also differs on the original building date. Do not silently resolve those accounts into one construction sequence. The inspected 1938 images establish the visible facade arrangement before the target regardless of which remodeling record explains it.[S02][S06][S07]

For a later diagram or scene-detail proposal, use the photographs to support the pylon's position and general silhouette, the marquee's articulated outline and the entrance/box-office arrangement. Any metric height, projection, sign-letter spacing, glazing subdivision or lighting intensity would remain an explicit design parameter until a dimensioned drawing or a calibrated view is found. The photographs do **not** show the rear wall clearly enough to date the roughly six-metre-scale source-derived rear difference already flagged between the earlier and corrected Sanborn traces. This pass does not settle that extension.

The two photographs remain outside the Git deliverable as research references. Their institutional links, identifiers and dated design recommendations are recorded here; no reproduction-rights inference is made.

## Bank: source height annotations and stronger shape evidence

The separately completed [bank follow-up](north_frontage_followup.md) recovered the original-sized Commons crop of the ground-floor plan attributed to *Buildings and Building Management*, 8 April 1929. I inspected that file. It supports a broad rectangular body with a chamfered corner, but contains **no exterior dimension labels or graphic scale**. The full journal issue was not recovered. Attribution remains dependent on the image repository's bibliographic record.[S08]

The new edition-key evidence is retained in [`followup/edition_key/`](followup/edition_key/), with exact acquisition URLs, hashes, native dimensions, crop coordinates and literal legend transcriptions in `edition_key_manifest.json`. Both key-map halves print **JAN. 1941**. The symbol panel carries **7-37 (PACIFIC)**. Those labels date particular printed material, not each building correction. Key map 1's correction record includes a final **11/50** entry in its correction-date column; the attachment-date handwriting is not confidently transcribed.[S09]

The key explicitly distinguishes roof-line height in feet from story count, and distinguishes street width between block boundaries from curb-to-curb width. This independently reinforces the existing decision to treat the printed 100-foot street reservation separately from synthetic carriageway and sidewalk widths.

| Corrected bank annotation | Supported interpretation of the later source | Exact unit conversion, not an independently measured target height |
| --- | --- | ---: |
| `6B`, `70′` | Six stories with a basement; corresponding printed roof-line height.[S01][S09][S10] | 21.336 m |
| `8B`, `90′` | Eight stories with a basement; corresponding printed roof-line height.[S01][S09][S10] | 27.432 m |
| `14B`, `183′` | Fourteen-story/basement label in the corner-tower region and its printed roof-line height.[S01][S09][S10] | 55.7784 m |

The conversion uses 0.3048 m per foot. The decimals preserve arithmetic, not architectural precision. They do not identify each occupied floor, prove a uniform floor height, establish the top of a finial/flagpole, or transfer the corrected-map measurements to January 1939. If used as an optional vertical reconstruction, label the option **corrected-source roof-line hypothesis**, retain the old synthetic option, and keep uncertainty visible. The traced corner region should retain its irregular source proportions rather than being replaced by a mathematically regular octagon.

The existing Huntington view cataloged **1937** shows the bank and surrounding frontage and names Christie, Montmartre and J.C. Penney in its description. Its date is catalog-derived from a theatre banner. It remains useful contemporary context but is not a calibrated elevation or a plan of hidden roofs.[S11] The related aerial `photCL_555_06_1988` has the broad catalog range **1935–1945**, which straddles the target and therefore cannot alone date the theatre extension.[S12]

## Access outcomes and unverified leads

The public LADBS **PRISM** landing page returned **HTTP 403**, displaying “The request is blocked.” One browser reload produced the same result. No CAPTCHA, sign-in flow, permit result, or drawing was reached. This pass therefore obtained **no permit evidence**; it does not infer that records are absent.[S13]

The USC elevated theatre image lead `2A3BF19TJR2` returned HTTP 403 through direct retrieval. The older UCLA/Calisphere theatre link returned 404. These outcomes leave the rear-extension investigation open rather than supplying a negative finding.

Potential contemporary publications for the Glidden construction/sale are listed below as **unverified retrieval leads only**. The Google Books endpoints returned HTTP 429; no issue page was independently inspected in this pass, and focused Internet Archive title/year searches returned no matching catalog result. None of these leads is used to admit the 6738–6728 target geometry or assign a 1939 name.

- *The Hotel World*, 1 December 1917, Google volume `3N5LAQAAMAAJ`, page locator `RA20-PA14`: [primary-scan lead](https://www.google.com/books/edition/The_Hotel_World/3N5LAQAAMAAJ?hl=en&gbpv=1&pg=RA20-PA14).
- *Southwest Builder and Contractor*, 12 October 1917, Google volume `npE9AQAAMAAJ`, page locator `RA15-PA26`: [primary-scan lead](https://www.google.com/books/edition/Southwest_Builder_and_Contractor/npE9AQAAMAAJ?hl=en&gbpv=1&pg=RA15-PA26).
- *Holly Leaves*, 6 December 1919, Google volume cataloged as *Hollywood Movie Novels*, `1MxRAAAAYAAJ`, page locator `RA22-PA3`: [primary-scan lead](https://www.google.com/books/edition/Hollywood_Movie_Novels/1MxRAAAAYAAJ?hl=en&gbpv=1&pg=RA22-PA3).
- *The Hotel World*, 27 December 1919, Google volume `kt9LAQAAMAAJ`, page locator `RA22-PA19`: [primary-scan lead](https://www.google.com/books/edition/The_Hotel_World/kt9LAQAAMAAJ?hl=en&gbpv=1&pg=RA22-PA19).

The 1921 Baist plate 40 catalog explicitly warns that the map has pasted updates of unknown dates. Even if its Christie label is confirmed at larger scale, the base publication year alone cannot date that label. It was not adopted as an independent target-date control.[S14]

## Next evidence that would change a decision

1. **6765–6773:** a dated building/site plan locating the actual rear wall, or a contemporary aerial that distinguishes the front office/retail body from later factory space. Until then the shallow mask must remain a disclosed cutoff.
2. **6743–6747 / 1704–1712 McCadden:** a 1938–1939 directory, opening notice or alteration drawing assigning Pickwick's space to the two shells and confirming whether their internal connection existed by January 1939.
3. **6776–6768 and 6762–6756:** permits or imagery linking the representative 6768/6758 entries to complete address ranges and their rear light wells. These would permit a specific decision on the full southern envelopes.
4. **6738–6728:** a contemporary Christie/Glidden plan, directory or dated photograph identifying this older component separately from the 1922 tower. Recover the cited periodical pages before assigning their reported construction or sale dates.
5. **Hollywood Theatre:** a pre-1939 plan or sufficiently dated aerial exposing the rear wall. Facade remodel dates alone cannot date the plan extension.
6. **First National Bank:** the complete 1929 article, a dimensioned plan/elevation, or a dated alteration record resolving building versus property boundaries after Highland's widening. The modern assessor dimensions must not be substituted for historical wall dimensions.

## Sources inspected or explicitly marked as leads

**S01 — Native Sanborn states.** Library of Congress items [1919 Volume 10](https://www.loc.gov/item/sanborn00656_021/) and [Volume 10 corrected through November 1950](https://www.loc.gov/item/sanborn00656_059/), sheets 1019 and 1048. Native JPEGs already retained in `raw/`. The source-date/target-date distinctions of the first review remain unchanged.

**S02 — NPS nomination.** [Hollywood Boulevard Commercial and Entertainment District, NRIS 85000704](https://npgallery.nps.gov/GetAsset/236d3254-47ee-4b31-9045-c2999cc465f2), 1985. PDF page 17: items 35/38; page 20: item 61; page 28: items 60/62/63. Pages given are PDF page numbers, not internal inventory pagination.

**S03 — City designated-resource address list.** [Appendix L, Designated Resources in the Hollywood CPA](https://planning.lacity.gov/eir/Hollywood_CPU/Deir/files/Appendix%20L%20Designated%20Resources%20in%20the%20Hollywood%20CPA.pdf). PDF pages 29/30/42; printed pages 28/29/41. This is the exact inspected appendix, distinct from similarly titled later appendices.

**S04 — LAPL Pickwick catalog.** [Pickwick Bookshop, photo125211](https://tessa2.lapl.org/digital/collection/photos/id/125211/); [catalog JSON](https://tessa2.lapl.org/digital/api/singleitem/collection/photos/id/125211). William Reagh photograph dated 1972, order 00071477, accession A-005-2054x5. The 1938 opening is a retrospective catalog statement.

**S05 — City entertainment context.** [SurveyLA, Commercial Properties Associated with the Entertainment Industry, 1908–1980](https://planning.lacity.gov/odocument/e212fb26-95d8-48e5-b7a9-a60958f33b09/7.3_Commercial_Properties_Associated_with_the_Entertainment_Industry_1908-1980.pdf), PDF page 17 / printed page15. Inspected passage places the Embassy Club at 6773.

**S06 — LAPL 1938 theatre view.** [Photo87025](https://tessa2.lapl.org/digital/collection/photos/id/87025); [catalog JSON](https://tessa2.lapl.org/digital/api/singleitem/collection/photos/id/87025); [image service](https://tessa2.lapl.org/iiif/2/photos:87025/full/full/0/default.jpg).

**S07 — LAPL 1938 theatre view.** [Photo108558](https://tessa2.lapl.org/digital/collection/photos/id/108558); [catalog JSON](https://tessa2.lapl.org/digital/api/singleitem/collection/photos/id/108558); [image service](https://tessa2.lapl.org/iiif/2/photos:108558/full/full/0/default.jpg).

**S08 — Recovered bank-plan reproduction.** [Commons file record](https://commons.wikimedia.org/wiki/File:Hollywood_First_National_Building_ground_floor_plan.png); original crop retained in `followup/north_frontage/commons_ground_plan.png`. Publication attribution is not independently checked against the whole 1929 issue.

**S09 — Edition key and correction record.** [MapSnap corrected-volume key-map annotation](https://data.mapsnap.org/runs/v1.3/iiif/loc/sanborn00656_059.keymap.iiif.json), linking LOC image services for `00656_10_1950-0000a` and `00656_10_1950-0000b`. Full URLs and native image/crop hashes in `followup/edition_key/edition_key_manifest.json`.

**S10 — LOC interpretation guidance.** [Interpreting Sanborn Maps](https://guides.loc.gov/fire-insurance-maps/sanborn-interpreting), especially abbreviations, line styles and corrected editions. General explanation checked against the inspected volume-specific key.

**S11 — Huntington 1937 context photograph.** [Hollywood Blvd. at Highland Ave., Hollywood, Cal.](https://www.huntington.org/collections/lib-p15150coll2-18029), Bob Plunkett, `photCL_555_06_1964`; catalog date 1937, derived from the banner. Research image only; no absolute dimensions inferred.

**S12 — Huntington aerial with unresolved exact date.** [Hollywood Blvd.](https://www.huntington.org/collections/lib-p15150coll2-18050), `photCL_555_06_1988`, catalog range 1935–1945. Description inspected; no pre-target dating adopted.

**S13 — LADBS permit portal.** [PRISM](https://prism.dbs.lacity.gov/) and [public help](https://prism.dbs.lacity.gov/help). Public landing-page denial recorded 12 December 2026; no record-level result.

**S14 — Baist temporal caution.** [Plate 40, Los Angeles, 1921, David Rumsey Collection 6812.047](https://www.davidrumsey.com/luna/servlet/detail/RUMSEY~8~1~246123~5514778:Plate-40,-Los-Angeles,-California-). Catalog states that subsequent pasted updates have unknown dates; no target-date label inference adopted.
