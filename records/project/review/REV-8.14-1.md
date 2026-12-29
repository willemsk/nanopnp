---
id: REV-8.14-1
title: A biological assembly's copied chains do not survive Prepare
area: structure
severity: medium
status: fixed
ruling: none; WP8.19's item 21, as recommended
---

# REV-8.14-1: a biological assembly's copied chains do not survive Prepare

*Area:* structure. *Severity:* medium. *Found:* the grounding of WP8.14's plan
([the plan](../../plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md), D7), on 20 December
2026.

The RCSB databank serves each entry as deposited, `<ID>.cif.gz`, and each of its biological assemblies,
`<ID>-assembly<k>.cif.gz`. Where the crystal's symmetry makes the pore, the deposited entry holds a part of it: 1UUN
holds chains A and B of an octamer. Its assembly file holds all eight, the copies named `A-2`, `B-2` to `B-4`, and
`structure.orient.protein_chains` reads those eight names. `orient_pore` then writes its PDB file through
MDAnalysis, whose chain column holds one character: the file it wrote reads back as chains A, B and X, so the six
copies are no longer told apart, and stage 1 cannot find a ring of eight. A user who downloads the assembly by hand
meets the same fault today. Not measured: whether stage 1 reads the assembly's mmCIF file whole when it is named
without Prepare.

*Recommendation:* the project plan after Phase 8's close, or the package that next changes `structure/orient.py`,
gives each chain of a prepared file one character through `structure.ensemble.chain_characters`, as stage 1's
export does, and records the map in the preparation's record; the fetch then gains its `--assembly`. Until then
WP8.14's fetch downloads the deposited entry, which holds the whole pore wherever the pore was deposited whole, as
2WCD's is. Not a small edit, since the record's format and Prepare's chain list change with it.

*Fixed:* WP8.19's item 21. Where a chain that is kept has a longer name, every protein chain of the source file takes one
character, and the preparation's record keeps the map. The workbench writes a model's chains as the prepared file names
them and shows them as the original file does, and does the same to the chains of a linked variant that reads the file through
its parent. The fetch takes an assembly since item 22.
