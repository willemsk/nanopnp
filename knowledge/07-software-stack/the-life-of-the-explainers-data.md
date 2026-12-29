---
type: Library Behaviour
title: The life of the explainers' data
description: What pins a computed set of results that a page shows for months, which change makes it stale, and what a repeated solve and a one-byte map can and cannot reproduce.
tags:
- software
- documentation
- provenance
sources:
- id: spec-841
  resource: specification/08-implementation-plan/04-development-process.md
  title: SPECIFICATION.md §8.4.1, the release explainer-data
- id: wp0.1127-plan
  resource: records/plans/standalone/wp0.1127-interactive-explainers.md
  title: WP0.1127 plan, D5, D15, Q14, The data's life and Measured after the author's answers
generated:
  by: claude-code
  at: '2026-12-28T00:00:00Z'
verified:
- by: process:tests/tier1/validation/test_explainers.py::test_ver132_an_edited_study_fails_the_build_and_an_edited_solver_gives_a_notice_alone
  at: '2026-12-28T00:00:00Z'
- by: process:tests/tier1/validation/test_explainers.py::test_ver132_the_confirmation_is_silent_on_the_same_tree_and_names_what_changed
  at: '2026-12-28T00:00:00Z'
- by: process:tests/tier1/validation/test_explainers.py::test_ver132_a_solve_from_scratch_made_twice_is_no_second_start
  at: '2026-12-28T00:00:00Z'
- by: process:tests/tier1/validation/test_explainers.py::test_ver132_each_map_read_back_is_the_field_of_its_own_state
  at: '2026-12-28T00:00:00Z'
---

## The life of the explainers' data

The interactive pages of `docs/explore/` show solves made once and kept (§8.4.1 says who starts them and when). This
note records what such a set needs in order to stay true.

### What pins it

- **The mesh and the atoms travel with the data.** A mesh built from a structure differs from one machine to the next,
  so a solve repeated from the case alone would differ by its mesh too. The run stores both files under their SHA-256,
  and every later check solves on them.
- **The study's file is held by its bytes.** An index names the SHA-256 of its study's file and base case. An edit of
  either, a word of prose included, stops the documentation's build, because the page would describe other data
  **[tested: tests/tier1/validation/test_explainers.py::test_ver132_an_edited_study_fails_the_build_and_an_edited_solver_gives_a_notice_alone]**.
  Correct a study's wording before its run starts. `.gitattributes` keeps the line ends, since a Windows checkout would
  otherwise change the digest.
- **The solver is held by a digest of its files,** which only informs. Nearly every change of the program moves it and
  few move a current. A digest over bytes survives a rebase or a regrouping of commits, which a commit's id does not.

### What tells that it is stale

Solving a few states again on the pinned files and comparing them is the test that counts
(`uv run just explainer-confirm`). Each time it solves into an empty store: a store that holds the earlier solve returns
it, and the comparison then passes whatever changed **[tested:
tests/tier1/validation/test_explainers.py::test_ver132_the_confirmation_is_silent_on_the_same_tree_and_names_what_changed]**.

On the same mesh file, a change of machine does not count as staleness: 80 states solved both on GitHub's runner and in a
session's container, and 30 solved there a second time, had the same currents in all six digits that an index keeps
**[verified][^wp0.1127-run]**. So what `explainer-confirm` finds is the program's.

### A refusal belongs to a start

Whether a state solves can depend on where its solve starts. The full model at +150 mV failed from a cold start on two
meshes and solved from the solution at −150 mV on both. At 0.05 M, 8 of 13 voltages were refused when the sweep began at
0 mV, and none when it began from 0.15 M **[verified][^wp0.1127-plan]**. Therefore:

- an index names the start of each state, and a check takes the same one;
- two equal refusals show something of the solution only where they come from two starts. A solve that fails from a
  neighbour's state begins again from scratch, so the value it ends with is the solve from scratch's, however often it is
  tried **[tested: tests/tier1/validation/test_explainers.py::test_ver132_a_solve_from_scratch_made_twice_is_no_second_start]**.

### What one byte a value holds

A map stores each value as one byte on a scale of its file, so a value read back is right to one step of that scale
**[tested: tests/tier1/validation/test_explainers.py::test_ver132_each_map_read_back_is_the_field_of_its_own_state]**. That
is enough for a picture and for two digits of a reading. It is too little for a difference: at −150 mV, for seven of
eleven switches, at least 92% of the points of each ion's map moved by one step or less, so a map of the change would
mostly show the steps **[verified][^wp0.1127-plan]**. A state's five maps, on 41 × 121 points, take 8.3 kB compressed.

[^wp0.1127-run]: WP0.1127's plan, *Measured in the computation*, run 52245171592, 28 December 2026.
[^wp0.1127-plan]: WP0.1127's plan, Q14, *Measured after the author's answers* and *As built* of items 12 and 16 to 18, on ClyA (PDB 2WCD), 28 December 2026.
