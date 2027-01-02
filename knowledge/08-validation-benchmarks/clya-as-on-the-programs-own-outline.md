---
type: Validation
title: ClyA-AS on the program's own outline (WP12.04)
description: What 14 solves of ClyA-AS gave on the outline that the program draws from the paper's 50 charge frames, with the paper's charge and with the program's own, beside the same solves on the reference model's outline, the paper and the measured currents; and that pore's radius by height beside our probe's and HOLE's.
tags:
- validation
- clya
- geometry
- charge
sources:
- id: record
  resource: docs/project/clya-own-outline.json
  title: The record of the two columns and the three radii
- id: plan
  resource: records/plans/phase-12/wp12.04-clya-as-on-the-programs-own-outline.md
  title: WP12.04 plan, D5 to D8 and the Outcomes of items 7 and 8
generated:
  by: claude-code/0.11.0
  at: '2027-01-02T00:00:00Z'
verified:
- by: process:tests/tier1/validation/test_own_outline.py::test_ver163_val16_the_committed_record_stands_beside_the_committed_values
  at: '2027-01-02T00:00:00Z'
---

## ClyA-AS on the program's own outline (WP12.04)

Stages 1 to 5 drew the outline from the paper's charge frames 50 to 99, every hydrogen as the frames hold it
(`geometry.density.atoms: as_loaded`) and every other key at its default. The full model was solved on it at 14 points,
at the default mesh sizes (45,020 triangles at 0.05 and 0.5 M, 49,622 at 3 M), element order 2 and no stabilisation, in two
columns: with the paper's charge file, and with the charge that stage 7 makes from the same frames by PDB2PQR and
PROPKA. The gated leg is the same model on the reference model's outline, with the paper's charge. Each value below is read
from the record, which holds all of them
[tested: test_ver163_val16_the_committed_record_stands_beside_the_committed_values].

### What the outline alone changes

With the paper's charge the two differ in the outline alone. Its narrowest point is 1.6112 nm at z = −1.325 nm, as
[the trajectory gave it](../04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md#15-the-ensemble-against-the-reference-polygon).

| Salt | Current against the gated leg | Water flow against the gated leg | Current against the paper |
|---|---|---|---|
| 0.05 M | −0.5 to −2.1 % | −4.3 to −5.1 % | −1.4 to −1.7 % |
| 0.5 M | −4.3 to −4.9 % | −4.5 to −4.8 % | −3.2 to −4.2 % |
| 3 M | −4.7 % | −6.6 to −6.7 % | −3.6 to −3.7 % |

- **The narrower lumen accounts for it at high salt [verified].[^record]** §1.5 of that note gives this outline 5.56 % less
  conductance as a resistor in bulk, and 4.40 % less in an uncharged solve at 1 M with the access resistance. At 0.05 M the
  narrower lumen costs less current, most likely because the ions at the charged wall carry most of it there, which no run
  has tested.
- **Against the measured currents** the own outline is further off at 0.5 and 3 M, 3.6 to 7.8 % low where the gated leg is
  at most 3.0 % off, and a little nearer at 0.05 M, +4.5 and +13 % against +5.5 and +15 % [verified].[^record]
- **The reference's outline is not a target here.** It was widened by hand by 0.187 nm after it was drawn (§1.5 of the
  same note).

### What the program's own charge changes

Against the column with the paper's charge, on the same outline and mesh [verified]:[^record]

| Salt and bias | Current | Water flow | Cation transport number |
|---|---|---|---|
| 0.05 M, −200 and −150 mV | +0.9 and −1.2 % | −0.2 and −1.6 % | −0.031 and −0.028 |
| 0.05 M, +150 and +200 mV | −22 and −26 % | −18 and −20 % | −0.012 and −0.008 |
| 0.5 M, −150, +50 and +150 mV | +6.2, −2.5 and −5.6 % | −15 % at each | −0.060, −0.043 and −0.038 |
| 3 M, ±150 and ±200 mV | −0.1 to +0.5 % | −18 to −19 % | −0.022 to −0.023 |

- **The water flow suffers most.** From 0.5 M up it is 18 to 24 % below the paper's, of which the outline alone makes 4 to
  7 %. The pore is less cation-selective at every point.
- **Against the measured currents** it is no better on the whole. It is −2.0, −8.6 and −9.0 % off at 0.5 M and −150, +50
  and +150 mV, where twice the standard deviation is 2.9 to 3.8 %, and 4.4 and 7.3 % low at 3 M. At 0.05 M it is +3.2 and
  −12 % off, within twice the standard deviation of 18 %. Less current at a positive bias there also takes away most of the
  rectification: the current at +150 mV is 1.16 times that at −150 mV, against 1.47 with the paper's charge and 1.36
  measured.
- **The two charges differ mainly at the chains' ends [verified].[^map]** Between z = −2.5 and −1 nm the program's holds
  11.3 e more, and beyond r = 5 nm between z = 7.5 and 9 nm 11.3 e less. Elsewhere the difference changes sign from place
  to place, with at most 1.9 e in any one cell of a grid 0.5 to 2.3 nm wide and 1 to 3.5 nm high.
- **The likely reason** is therefore the positive charge beside the narrow *trans* entrance, which cancels part of the
  negative charge that draws cations, and the water with them, through the narrowest part. No run has tested the ends
  apart from the rest (REV-12.04-2).

The columns differ in more than the version of PDB2PQR. The paper's frames charge the start of one chain of twelve and
the end of one, and the program charges all 24 ends: +1 e at 11 more starts beside the *trans* entrance, and −1 e at 11
more ends on the outer wall ([the measured
ends](../04-clya-geometry-and-charge/the-atoms-and-chain-ends-of-the-charge-frames.md)). Both hold −72 e in all.

### The radius by height, beside our probe and HOLE

The outline is where the averaged density falls to its level. Our probe and HOLE 2.3.2 each measure the free sphere
between the atoms of a frame, and both curves are means over the 50 frames, at 285 heights from −1.925 to 12.275 nm
[verified].[^record]

| | Narrowest | At |
|---|---|---|
| The outline | 1.6112 nm | z = −1.325 nm |
| HOLE | 1.3371 nm | z = −1.375 nm |
| Our probe | 1.0942 nm | z = −1.575 nm |

- **HOLE reads wider than our probe at every height,** by 0.030 to 0.256 nm, and by at most 0.092 nm above z = 0. Our
  probe stands on the axis, and HOLE moves its sphere to where it is largest. In a frame HOLE's radius is never more than
  the probe's by more than its centre's distance from the axis, within 0.0001 nm [verified].[^trial] The constriction of
  the simulated pore is not centred on the axis, so the two part most there. On the crystal structure, which is
  symmetric, they part by at most 0.0121 nm [verified].[^plan]
- **The outline is wider than both,** by 0.13 to 0.83 nm against HOLE. It is the mean wall that the model solves with, and
  not the largest sphere that passes.

[^record]: `docs/project/clya-own-outline.json`, solved on `66a288c`; its figure stands beside it.
[^map]: The committed charge file beside the leg's own, each summed over the cells of one grid in r and z, at WP12.04's item 8; not
    committed.
[^trial]: Every frame's run of HOLE beside our probe, at WP12.04's item 8, on the code of `47b03bd`; not committed.
[^plan]: WP12.04 plan, the Outcomes of items 7 and 8.
