---
type: Library Behaviour
title: A structure placed in its membrane by OPM (WP8.19)
description: What the OPM database's file of a membrane protein holds, the frame it is given in, where it is fetched from, and what its interface answers.
tags:
- software
- library-behaviour
- structure
sources:
- id: wp8.19-plan
  resource: records/plans/phase-8/wp8.19-the-close.md
  title: WP8.19 plan, the Grounding of D11, read on 26 December 2026
- id: fetch
  resource: src/nanopnp/structure/fetch.py
  title: The fetch of a deposited structure
generated:
  by: claude-code/0.9.0-alpha.30
  at: '2026-12-27T00:00:00Z'
---

## A structure placed in its membrane by OPM (WP8.19)

OPM (Orientations of Proteins in Membranes) holds each membrane protein as one biological unit, placed in its lipid
bilayer by calculation ([Lomize et al. (2012)][lomize2012]). `nanopnp project fetch --source opm` takes its file
(VER-116 (e)).

- **The frame.** z runs along the membrane's normal, and z = 0 is the bilayer's centre ([Lomize et al.
  (2022)][lomize2022]) [verified]. The project's frame puts z = 0 there too, so an OPM file needs no shift in z, and
  *Prepare structure* and `nanopnp prepare --keep-height` keep its height.
- **The height agrees with ClyA's.** The C-alpha atoms of `2wcd.pdb` have their centroid at z = 5.696 nm, against the
  validated 5.6553 nm of `nanopnp_dev/geometry.py`: 0.04 nm apart, by two independent routes.[^plan] [verified]
- **What a file holds.** `2wcd.pdb` holds one dodecamer, chains A to L, with no water, and 3,834 atoms of the residue
  `DUM` in two planes at z = ±15.4 Å, the bilayer's two faces. `1uun.pdb` holds an octamer, 380 waters and planes at
  ±20.35 Å. `select_atoms("protein")` leaves out the dummy atoms and the waters.[^plan] [verified]
- **Where a file is.** `https://biomembhub.org/shared/opm-assets/pdb/<id>.pdb`, the ID in lower case, as plain PDB text.
  Only the script of OPM's own site names that address, so it may move; `NANOPNP_OPM_SERVER` replaces it. A protein that
  OPM does not hold, such as `1ubq`, answers 404.[^plan] [verified]
- **Its interface gives no file.** The *OPM Data API* 1.1.0 answers records alone, by the ID in lower case: `2wcd` gives
  a thickness of 30.8 Å with an error of 0.7 Å, a tilt of 0 and 12 subunits. nanopnp does not read it (REV-8.19-4).[^plan]
  [verified]
- **Its terms.** The interface is under Apache 2.0. No terms for the files were found, so nanopnp ships none of them and
  names the papers to cite after each fetch.[^plan] [verified]

[^plan]: WP8.19's plan, `records/plans/phase-8/wp8.19-the-close.md`, *Grounding* under D11: two files, the site's script and
    the interface's description, each read on 26 December 2026.

<!-- bibliography-refs:start -->
[lomize2012]: ../../docs/reference/bibliography.md#lomize2012
[lomize2022]: ../../docs/reference/bibliography.md#lomize2022
<!-- bibliography-refs:end -->
