---
id: REV-7.17-1
title: The paper's charge frames do not register to the prod5 trajectory at one histidine, so the generated outline's five points are refused
area: charge
severity: medium
status: accepted
ruling: 'found at WP7.17''s item 2, where RUL-7.17-2 reports a refusal of the generated outline''s route and keeps the 27 rows; accepted for Phase 12, the validation, by the author at the ship: WP12.04 (RUL-P12.1-8)'
---

# REV-7.17-1: The paper's charge frames do not register to the prod5 trajectory at one histidine, so the generated outline's five points are refused

Found by WP7.17's item 2 ([its plan](../../plans/phase-7/wp7.17-the-close.md)). The comparison solves the five frozen
points once more on the outline that stages 1 to 5 build from `prod5_clya_as.pdb` and `.dcd`, with the paper's 50
charge frames, relabelled chains A to L (RUL-7.17-5), as `inputs.pqr` beside `structure:`. Each of the five refuses at
its charge step, in 22 s:

> PQRError: … frame 0 does not register to stage 1's frame 0: 1 of the ensemble's 26173 heavy atoms lie farther than
> 0.01 Å from every heavy atom of their residue in the PQR; the first is CG of HIS 292 of chain 'C', 1.0630 Å from
> the nearest (section 5.3.1 NOTE on inputs:).

Read outside the program, frame by frame (PQR frame 50 + k against DCD frame 48 + k, the `FLIPPABLE` atoms left out
as `charge/protonation.py:_register` leaves them): in 33 of the 50 frames one heavy atom is off, always CG of HSE 292
of chain C, 1.045 to 1.156 Å; the other 17 frames register. At frame 50 the residue's ring does not match atom for
atom: the trajectory's ND1 lies on the PQR's CG, its NE2 on the PQR's CD2 and its CD2 on the PQR's NE2, and its CG is
1.063 Å from the PQR's CE1, its nearest. The other eleven protomers' HSE 292 register. The ring of that one residue
is laid differently in the two files: PDB2PQR 2.1.1 rebuilt it, or the trajectory's topology names it out of order.

`FLIPPABLE`'s docstring holds that a flip moves the ring's four flippable atoms and no other; here CG moves too, so
the check refuses, as §5.3.1's NOTE on `inputs:` asks. The 27 rows on the reference outline are unaffected: without
`structure:` the charge step checks no residue.

*Recommendation:* Phase 12's VAL-16, which starts from `validation/paper.py`, reads the trajectory's bonds for HSE 292
of chain C at frame 48. If the trajectory's ring is misnamed, the comparison renames it in the bundle, as RUL-7.17-5
relabels chains, and solves the five points; if PDB2PQR rebuilt it, VAL-16 states which ring the charge takes and
whether the registration's tolerance holds a rebuilt ring as it holds a flip. No tolerance is widened to pass it.

**Accepted** at the ship of Phase 7 (the author's answer, as its reviewer recommends): placed in Phase 12, the
validation, whose VAL-16 reads the trajectory's bonds.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04, which solves the recorded leg of VAL-16 and VAL-17 on the program's own outline.
