# Research data and limitations

- `sources.csv` is the active source catalog. It retains the 31 IDs from the
  initial audit, adds seventeen Sanborn/control/history references, and incorporates
  subsequent inspection corrections.
- [`sanborn_highland/`](sanborn_highland/README.md) contains the 12 December
  georeferencing review: four native review sheets, two edition-key images,
  annotations, independent controls,
  traced outlines, target-date decisions and reproducible scene inputs.
- `first_block/` contains direct observations, procurement targets and acquisition
  metadata. It contains no archival photograph pixels.
- `route_audit_2026-12-10/` is a historical snapshot of the preliminary study.
  Its README describes the state of research on that date. Later inspection has
  corrected the characterization of H03; consult the active catalog and notes.

The original route geometry, evidence markers and buffer polygons are approximate
planning constructs. A marker is not an established camera pose; a buffer is not
a historic parcel boundary. These files must not be silently relabeled as measured
1939 reconstruction data.

## Significant correction, 11 December 2026

Directly inspecting H03 shows a tilted close view of the Hollywood Theatre blade
sign/marquee, neighbouring signs and seasonal decorations. The earlier description
of it as a matching night street view for H01 was incorrect. Only local sign and
lighting evidence is supported by the inspected image.

## Source files and rights

Public URLs and factual observations are recorded here. Retrieved archive photo
previews and report scans remain outside the deliverable. The Sanborn review
retains four LOC review sheets plus two edition-key images; the LOC describes its online Sanborn collection as
public domain. MapSnap's georeferencing annotations carry their own ODbL notice.
See the review's source manifest and credit section for the exact inputs.

The procedural model, its materials, renders and scale-car geometry are original
development assets generated from the JSON scene definition. No historic image is
used as a texture. This is not a legal clearance of future architecture, signage,
advertising, vehicle branding or other content.
