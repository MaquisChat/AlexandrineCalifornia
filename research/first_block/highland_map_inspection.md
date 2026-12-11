# Highland map inspection — 11 December 2026

## Completed observation
The 150-page City of Los Angeles report at [18-0499_misc_05-31-2018.pdf](https://cityclerk.lacity.org/onlinedocs/2018/18-0499_misc_05-31-2018.pdf) was downloaded. PDF pages **143–144** (internal appendix pages **4–5**) were rendered and visually inspected, including larger top-block excerpts. They reproduce Sanborn **Hollywood District sheet 1048**. No map was georeferenced and no geometrical coordinates or widths were adopted.

## Correct first-block sheet targets
Sheet 1048 covers **south of Hollywood Boulevard**, east of Highland Avenue, west of Las Palmas Avenue, down to Sunset Boulevard. McCadden, Hawthorn/Hawthorne and Selma are visible. The margins explicitly reference **1019 north**, **1047 west**, **1049 east**, and **1079 south**. Therefore **1019 and 1048** are the initial acquisition targets for both sides of Hollywood east of Highland. 1047 and the northwest sheet identified by the key are optional intersection-return context. Margin references are printed sheet numbers, not LOC `sp=` image ordinals.

The northeast-corner First National Bank seen in H01 is **not covered by the detailed southern block on 1048**. A BANK label on the later south-side sheet concerns another corner building and must not be used to position the First National Bank.

## Date handling
The page 143 caption reads: Los Angeles Sanborn Fire Insurance Map 1906–Jan 1950, Vol. 10, 1919, Sht.1048. It combines a set range and original volume year. It is visibly an earlier built condition than 144, but this reproduction alone does not authenticate an untouched 1919 sheet. Record it as **earlier-state reproduction, 1919 referenced, revision provenance unresolved**.

The page 144 caption explicitly names **1919–November 1950**, sheet 1048 (within a set described as 1906–January 1951). Treat it as **revised through 1950** and unsuitable as an unqualified 1939 snapshot. The two reproductions differ substantially, including development east of McCadden. Footprints can guide comparison and procurement; they do not establish 1939 existence by themselves.

## Printed geometry
Frontage subdivisions, building outlines, occupancy labels, rear structures, vacant ground and a feet-based scale are visible. The bounded inspection did **not** reliably establish street/curb or building dimensions. Small circles and numerals can encode water infrastructure, construction or other Sanborn information; none has been translated into road width. Obtain higher-quality primary sheets and interpret the legend before digitization.

## Primary LOC acquisition references
- Revised volume item: https://www.loc.gov/item/sanborn00656_059/
- Digital resource: https://www.loc.gov/resource/g4364lm.g4364lm_g00656195010/
- Volume metadata: Sanborn Map Company, 1919–November 1950, Vol. 10; 93 sheets,94 displayed images including key. The indexed LOC record lists public-domain reuse and the credit Library of Congress, Geography and Map Division, Sanborn Maps Collection.
- Original 1919 volume resource independently located in primary LOC search results: https://www.loc.gov/resource/g4364lm.g4364lm_g00656191910/
- Verified example page of that 1919 resource: https://www.loc.gov/resource/g4364lm.g4364lm_g00656191910/?sp=21
- The 1919 resource metadata says 104 sheets. **Image 21 has not been inspected and is NOT identified as sheet 1019 or 1048.** Its URL establishes the volume only.

The direct LOC item JSON and IIIF manifest endpoints returned HTTP 403 in this environment. The resource pages were also unavailable through the web reader. No image ordinal, exact native tile URL, or complete key was recovered. Those remain explicit acquisition tasks. The city report enabled actual map inspection despite that access limitation.

## Procurement checklist
1. Acquire the original 1919 key and sheets 1019 and 1048 from the 1919 resource; record each exact image ordinal and native image identifier from the returned manifest.
2. Acquire the corrected-to-November 1950 key and sheets 1019 and 1048 from item sanborn00656_059; inspect corrections and pasteovers.
3. Reconcile changed footprints with 1937 H01 and dated permits or other 1930s evidence. Keep unresolved changes unmodeled or clearly inferred.
4. Read street and parcel annotations at original resolution; establish meaning from the map legend before assigning dimensions.
5. Georeference only after identifying trustworthy control points, then report fit and independent check error.

## Local files and restrictions
- `city_highland_report.pdf` (64,756,008 bytes) is a scratch acquisition; no repository distribution.
- `highland_map_report_p143.png` and `_p144.png` are inspected whole-page renders.
- `highland_sheet 1048_top_p143.png` and `_p144.png` are inspected enlargements.
- `highland_map_evidence.csv` records six findings and limitations.
The municipal PDF is a reproduction containing third-party material. This audit does not assign the PDF a blanket licence. Prefer original LOC Sanborn scans for any future redistribution; retain item-level credit and rights evidence.
