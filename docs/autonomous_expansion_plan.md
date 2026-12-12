# Highland model: progress and autonomous expansion

## Authorization and scope

On 12 December 2026 the user approved publishing the reviewed Sanborn work and
continuing to expand the model without further routine input while they are away
for a few hours. This authorizes coherent commits and pushes to this repository.
It does not turn provisional geometry into measured history.

Continue the Hollywood/Highland intersection and approximately 150 metres east,
targeting **January 1939**. Preserve the original Stage 0/Unreal source unless a
separate, verified integration actually requires a change. Record evidence and
remaining uncertainty on every added component. Use normal fast-forward updates;
fetch and reconcile a changed remote head rather than force-pushing over it.

## Initial review checkpoint — published 12 December

Published to `main` as
[`a2b7bc3`](https://github.com/MaquisChat/AlexandrineCalifornia/commit/a2b7bc3341a25152ab2fd3e8d83b3de179f0b84b).

- Four native LOC scans: Volume 10 sheets 1019 and 1048, 1919 and corrected
  through November 1950, with MapSnap annotations and source hashes.
- Independent City controls and separate County parcel diagnostics. The two
  southern local affine placements have 1.45 m and 1.33 m withheld-check RMS.
  Revised northern 1019 retains approximately 7.34 m RMS disagreement and a
  10 m working review allowance; this is neither a guaranteed bound nor a CI.
- 35 source-state outlines, seven provisional January 1939 building candidates,
  source-date comparison layers, four rectified rasters and a portable QGIS project.
- A separate Blender review with 20 visible patch features and 13 hidden later
  comparisons, plus source metadata and overview/driver renders.
- Eight-page illustrated comparison; 20 tests pass; GIS relocation, mesh
  transfer and metadata checks pass. Unreal execution remains untested.

Detailed results: [review guide](../research/sanborn_highland/README.md),
[validation](validation_sanborn_2026-12-12.md), and
[scene contract](sanborn_scene_patch.md).

## Next bounded milestones

1. **Fill supported frontage gaps.** Identify omitted shops and commercial
   components using existing source traces, the National Register inventory,
   pre-target photographs and dated plans. Add only components with a defensible
   target-date interpretation. Preserve unresolved rear extensions as comparisons.
2. **Strengthen the northern frontage.** Obtain a legible original bank plan or
   widening survey. Separate normalized shape corroboration from actual measured
   dimensions. Do not fit away withheld-check errors or lower positional allowances
   without new independent evidence.
3. **Improve review geometry.** Split overly broad source envelopes where the scan
   supports separate components. Keep all heights, tower setbacks, curbs and grades
   explicitly provisional until individually evidenced. Correct visual artifacts
   without snapping buildings to invented curbs.
4. **Regenerate a coherent checkpoint.** Build affected GIS and scene outputs,
   inspect changes visually, run the meaningful existing checks, update the source
   catalog and dated progress entries, then commit and push the milestone.

## Execution rules for subsequent passes

Read this file, the latest repository head and the current research guide first.
Reuse acquired inputs and prior results. Inspect current files before editing;
earlier chat summaries are not authoritative over newer repository content.
Work in an isolated checkout if another worker is active. Keep changes scoped
and distinguish newly observed facts, historical inference and development
placeholders. Never silently label a 1950-only detail as January 1939.

Use only authorized public sources and the connected repository. No purchases,
archive correspondence, permission requests to third parties, or new external
publishing destinations are required. If a source is unavailable, record the
gap and continue the next useful task. If a genuine access or technical blocker
prevents further progress, preserve the work and report it accurately.

Each completed pass should append a dated entry here with the new evidence,
features added or rejected, relevant validation, and remaining priorities.
Commit messages should explain the historical or geometric improvement. Avoid
committing ZIP distributions, temporary crop grids, caches or Blender backups.

## Expansion checkpoint — 12 December 2026

The next model adds the 6765–6773 provisional frontage region and two separate
Pickwick-associated components. It moves the bank upper masses onto the printed
corner-tower region while keeping the 52 m vertical stack synthetic. Two southern
comparison shells preserve their mapped light wells. The previous synthetic
bank option remains hidden for comparison.

Current results: **37 source polygons/regions, 10 candidate components, 23 visible
extrusions and 13 hidden comparisons; 24 tests pass**. QGIS now includes two
optional Toberman frontage-diagnostic layers; all 13 vector/raster layers pass
portable readback. The three added property diagnostics give 3.50 m RMS and
4.19 m maximum; existing transforms and allowances are unchanged.

The edition key, recovered unscaled bank plan, modern property diagnostics,
additional City address associations and two 1938 theatre-photo references are
documented. The source catalog now contains 48 IDs. See
[expansion validation](validation_expansion_2026-12-12.md) and the
[expanded evidence report](../research/sanborn_highland/expansion_2026-12-12.md).

### Priorities for the following passes

1. Develop a clearly provisional Hollywood Theatre facade from the two 1938
   photograph references: pylon placement, marquee outline and box-office
   relationship. Do not infer the rear-extension date or absolute dimensions.
2. Resolve the actual rear wall at 6765–6773 and address-range chronology for the
   southern shop envelopes before admitting whole ranges as target geometry.
3. Seek dimensioned bank/widening plans; preserve the visible northern residuals
   until genuinely independent evidence supports a new registration decision.
4. Improve review navigation and provenance presentation if it makes these
   alternatives easier to inspect; keep the underlying source geometry reversible.

### Publication when the command-line checkout has no GitHub credential

The connected GitHub integration has working repository write access. The first
publication used immutable blob uploads, a tree based on the fetched parent,
and a commit/ref update with the expected branch head. A missing CLI credential
does not require asking the user to reconnect this already working integration.

Freeze a coherent staged snapshot before upload. Verify each uploaded Git blob
SHA and the final remote tree against the local staged tree, then create the
commit and update `main` only if its expected parent still matches. If the head
changed, fetch and reconcile instead of overwriting it. Large local binary reads
may require chunks because command output is capped; preserve full bytes and
verify hashes. Never expose authentication material or commit temporary payloads.
