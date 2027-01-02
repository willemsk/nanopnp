---
type: Numerical Result
title: The atoms and chain ends of ClyA-AS's charge frames
description: Which atoms the prod5 trajectory names wrongly and why, how the paper's 50 charge frames show it, and which of the twelve chains carry a charged start and end in those frames.
tags:
- clya
- charge
- structure
sources:
- id: rev
  resource: records/project/review/REV-7.17-1.md
  title: REV-7.17-1, the charge frame refused at one histidine, with what WP12.04 measured
- id: wp1204
  resource: records/plans/phase-12/wp12.04-clya-as-on-the-programs-own-outline.md
  title: WP12.04 plan, D7 and item 8's Outcomes
generated:
  by: claude-code/0.11.0
  at: '2027-01-02T00:00:00Z'
---

## The atoms and chain ends of ClyA-AS's charge frames

Measured on 2 January 2027 on the paper's 50 charge frames, PQR 50 to 99 of
[the author's archive](01-geometry-pipeline-as-executed.md#11-the-authors-md-archive-measured), and on
`prod5_clya_as.pdb`, which gives the trajectory its atoms' names.

### The trajectory names about 108 of a frame's 54,075 atoms wrongly [verified][^rev]

The trajectory took its names from one file and every frame's coordinates by position. PDB2PQR 2.1.1 does not write each
residue's atoms in the same order in each frame, so an atom can stand under the name of another atom of its residue.

- **Where:** in 302 residues, each in at least one frame: 173 glutamines, 10 histidines and 119 asparagines. In an
  asparagine only the two equal hydrogens of the amide change places, which changes nothing. In the glutamines and the
  histidines other atoms do.
- **Which names are right:** the frames' own. Under them every glutamine's CD–OE1 is 1.16 to 1.30 Å and NE2–HE21 0.90
  to 1.11 Å. Under the trajectory's they reach 2.19 Å and 1.57 Å or more, which no bond has.
- **What it reaches:** the outline of
  [§1.5](01-geometry-pipeline-as-executed.md#15-the-ensemble-against-the-reference-polygon), drawn from the
  trajectory on 30 September 2026, gave those atoms another atom's radius. The paper's charge was made from the frames,
  so it is not affected.
- **What the program notices:** nothing by itself. It refused the frames beside the trajectory only because one
  histidine's CG stood on a hydrogen (RUL-12.04-6). A structure written from the frames, each atom under its own
  frame's name, registers all 50 within 9 × 10⁻⁴ Å.

### One chain of the twelve has a charged start, and one a charged end [verified][^wp1204]

| Residue | In the paper's frames | Charge |
|---|---|---|
| GLU 7, the start | chain A holds `HT1` to `HT3`; the other 11 hold no end group | 0 on A, −1 e on each of the others |
| HIS 292, the end | chain L holds `OT1` and `OT2`; the other 11 hold one oxygen | −1 e on L, 0 on each of the others |

PDB2PQR 2.1.1 therefore treated the dodecamer as one chain. The missing 11 positive and 11 negative charges cancel, so the
net charge, −72 e, does not show it. Each start lies at r = 2.3 nm and z = −1.8 nm, beside the narrow *trans* entrance,
and each end at r = 5.3 nm and z = 8.2 nm, on the outer wall. The protein itself goes on after residue 292, to 303
([§1](01-geometry-pipeline-as-executed.md)), which the crystal structure does not show.

[^rev]: `records/project/review/REV-7.17-1.md`, *Measured at WP12.04's item 8* (2 January 2027).
[^wp1204]: `records/plans/phase-12/wp12.04-clya-as-on-the-programs-own-outline.md`, the Outcome under item 8 (the names and charges of residues 7 and 292 read from the 50 files).
