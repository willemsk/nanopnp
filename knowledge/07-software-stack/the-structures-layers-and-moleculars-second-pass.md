---
type: Library Behaviour
title: The structure's layers and Molecular's second pass (WP8.14)
description: What PDB2PQR, MDAnalysis, MolViewSpec, the RCSB file server and the browser were found to do while WP8.14 built the layers, the frames' fixture, Prepare's turning view and the fetch by PDB ID.
tags:
- software
- library-behaviour
- gui
- structure
sources:
- id: wp8.14-plan
  resource: records/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md
  title: WP8.14 plan, its Grounding for D7 and the Outcomes of items 9, 12, 14, 15 to 17 and 21
- id: wp8.14-measures
  resource: records/design/audit/wp8.14.json
  title: The record of WP8.14's measures, its faults fixed and the dielectric's state
- id: mvs-selectors
  resource: https://github.com/molstar/mol-view-spec
  title: MolViewSpec, the transform node and the component selectors (Context7, /molstar/mol-view-spec)
generated:
  by: claude-code/0.9.0-alpha.2
  at: '2026-12-20T00:00:00Z'
verified:
- by: process:tests/gui/suites/test_gui_molecular.py::test_ver116_r_a_layer_added_draws_with_the_camera_kept_no_structure_read_and_ctrl_z_drops_it
  at: '2026-12-20T00:00:00Z'
- by: process:tests/gui/suites/test_gui_molecular.py::test_ver116_s_a_typed_tilt_turns_orientation_with_no_save
  at: '2026-12-20T00:00:00Z'
- by: process:tests/tier1/gui/test_gui_molecular_side.py::test_ver116_j_a_typed_draft_draws_the_source_where_a_save_would_place_it
  at: '2026-12-20T00:00:00Z'
- by: process:tests/tier1/structure/test_structure_axis.py::test_ver116_a_placement_moves_the_atoms_as_orient_pore_writes_them
  at: '2026-12-20T00:00:00Z'
---

## The structure's layers and Molecular's second pass (WP8.14)

WP8.14 gave each molecular model a list of layers, a new model its first structure, Prepare a view that turns as the
user types, and Molecular a fetch by PDB ID (WB-109, WB-125, WB-126; VER-116). The plan and the specification hold
what was built; this note holds what the libraries and the browser were found to do while building it, building on
[the Molecular suite in the rebuilt workbench](the-molecular-suite-in-the-rebuilt-workbench.md).

### PDB2PQR refuses a frame displaced carelessly

The fixture `pore-frames` (`.claude/scripts/gui/pore.py`) needs frames that differ after the C-alpha superposition
yet build to their protonation, whose stage refuses any heavy atom PDB2PQR moved or rebuilt.[^plan] [verified]

- **A draw for each atom bends bonds.** On the cut of residues 100 to 130, PDB2PQR rebuilt 9 heavy atoms.
- **A draw for each residue pushes neighbours together.** A valine pushed against its neighbour was turned (2 atoms).
- **A draw for each chain, in any direction, slides a chain into the next.** On the whole pore of chains A to L of
  2WCD, PDB2PQR turned TRP 37 of chain F, its CG 0.1197 Å from where the frame put it.[^measures]
- **Each chain moved whole, away from the axis, builds.** The whole pore's three frames build in 122 s, their RMSD
  from the first 0.0177 and 0.0140 nm and `residue_rmsf_nm` 0.0024 to 0.0155 nm. A breathing of every chain alike
  also built, but gave each residue the same 0.0163 nm, so a variation layer drew one colour.[^measures]

### MDAnalysis gives a multi-model PDB a time it does not record

A PDB of `MODEL` records read by MDAnalysis has frames 1 ps apart, a time no field of the file holds. Ensemble's
*Frame shown* therefore names a frame's time only where the model names a trajectory.[^plan] [verified]

### MolViewSpec and the molecule view

- **A `transform` turns a structure as `placement` does.** Its `rotation` is the 3 × 3 matrix in column-major order and
  its `translation` in ångströms, so *Orientation* draws the source file under `placement`'s rotation and shift,
  which move the atoms to the coordinates `orient_pore` writes.[^plan][^mvs]
  [tested: tests/tier1/gui/test_gui_molecular_side.py::test_ver116_j_a_typed_draft_draws_the_source_where_a_save_would_place_it]
  [tested: tests/tier1/structure/test_structure_axis.py::test_ver116_a_placement_moves_the_atoms_as_orient_pore_writes_them]
  A typed tilt turns the drawn atoms with no save.
  [tested: web/tests/suites/molecular.test.ts::test_ver116_s_a_typed_tilt_turns_orientation_with_no_save]
- **A changed scene need not read its structure again.** The view keeps each file it read by its address while a
  scene names that address, so a layer added draws with the camera where it was and no request for the structure.
  [tested: web/tests/suites/molecular.test.ts::test_ver116_r_a_layer_added_draws_with_the_camera_kept_no_structure_read_and_ctrl_z_drops_it]
- **A plot beside the molecule shrinks Mol*'s pick target.** With *Net charge against pH* sharing the molecule's
  column, VER-106 (e)'s eight deep points missed every atom in about one run in three on a page 720 px tall; it opens
  a page 1,200 px tall.[^plan] [verified]

### The RCSB file server, and an assembly's chains

On 20 December 2026, `https://files.rcsb.org/download/1CRN.cif.gz`, `1crn.pdb.gz` and `1CRN-assembly1.cif.gz` each
answered 200 as `application/gzip`, and `0XXX.cif.gz` answered 404. The deposited 1UUN holds chains A and B of an
octamer; its assembly file names the copies `A-2` and `B-2` to `B-4`, which `orient_pore`'s PDB, written through
MDAnalysis's one-character chain column, read back as A, B and X. The fetch therefore downloaded the deposited entry
alone until WP8.19, when a prepared file gave each chain a character of its own and the fetch took an assembly
(REV-8.14-1).[^plan] [verified]

### The measures' timings

On four cores, K3's keyboard walk over Molecular took 133 s and over Meso 113 s once each step met its wait; with
broken keys it ran 351 s, every missed step waiting out its deadline. A refusal shown at a field vanished in seven
runs of eight where the value was typed before the earlier write's reads landed (REV-8.14-2).[^measures] [verified]

[^plan]: WP8.14's plan: the Grounding of D7, and the Outcomes of items 9, 12, 14, 15 to 17 and 21.
[^measures]: `records/design/audit/wp8.14.json`, `faults_fixed`, and the hand-off of item 21, `3dcc5e6`.
[^mvs]: MolViewSpec's `transform` node, `rotation` a column-major 3 × 3 matrix and `translation` a vector, read
    through Context7 (`/molstar/mol-view-spec`) at the plan.
