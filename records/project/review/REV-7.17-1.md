---
id: REV-7.17-1
title: The paper's charge frames do not register to the prod5 trajectory at one histidine, so the generated outline's five points are refused
area: charge
severity: medium
status: fixed
ruling: 'RUL-12.04-6, closed at WP12.04: the trajectory names the atoms out of order; found at WP7.17''s item 2, where RUL-7.17-2 reports a refusal of the generated outline''s route and keeps the 27 rows; accepted for Phase 12, the validation, by the author at the ship: WP12.04 (RUL-P12.1-8)'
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

**Measured at WP12.04's item 8** (2 January 2027), from the 50 files and `prod5_clya_as.pdb`, before the author's
answer. The trajectory names its atoms out of order: PDB2PQR 2.1.1 laid nothing wrongly. The trajectory took each
atom's name from one file and its coordinates by position, and PDB2PQR does not write every residue's atoms in the same
order in each frame.

- HSE 292 of chain C differs in order in 33 of the 50 frames and agrees in the other 17. In the 33, the trajectory's
  CG stands on the frame's HE1, a hydrogen, which is the 1.06 Å from CE1 above.
- Each atom written under the name that its own frame gives it, all 50 frames register, the worst atom 9 × 10⁻⁴ Å off.
- It is not one residue. 302 residues differ in order in at least one frame: 173 glutamines, 10 histidines and 119
  asparagines. In an asparagine only the two equal hydrogens of the amide change places. In a glutamine and a
  histidine heavy atoms do, 1,719 times over the 50 frames, and about 108 of a frame's 54,075 atoms then stand under
  the name of another kind of atom.
- The bonds say which names are right. Under the frames' own names, every glutamine's CD–OE1 is 1.16 to 1.30 Å and
  NE2–HE21 0.90 to 1.11 Å. Under the trajectory's, the renamed ones have CD–OE1 up to 2.19 Å and NE2–HE21 from 1.57 Å,
  and the renamed histidines CG–CB from 2.33 Å.
- The registration named one residue alone because it holds no flippable atom to its tolerance (`FLIPPABLE`), and
  accepts an atom that stands on any heavy atom of its residue. The CG of the other nine histidines stands on ND1.

The paper's charge was made from the frames themselves, so this does not reach it. The outline of
`knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md` §1.5 was drawn from the trajectory, so those
atoms had another atom's radius there.

**Accepted** at the ship of Phase 7 (the author's answer, as its reviewer recommends): placed in Phase 12, the
validation, whose VAL-16 reads the trajectory's bonds.

**Placed** (RUL-P12.1-8, 29 December 2026): WP12.04, which solves the recorded leg of VAL-16 and VAL-17 on the program's own outline.

**Closed** (RUL-12.04-6, 2 January 2027), as the author chose. Both conditions of the plan's D7 hold, and one cause
explains all 302 residues. No tolerance moved. The leg's structure is written from the frames, each atom under its own
frame's name. The misnamed atoms and what they reach are in
`knowledge/04-clya-geometry-and-charge/the-atoms-and-chain-ends-of-the-charge-frames.md`.
