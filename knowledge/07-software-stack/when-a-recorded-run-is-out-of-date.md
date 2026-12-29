---
type: Library Behaviour
title: When a recorded run is out of date, and what a fork of a model holds (WP8.31)
description: What a run's record leaves out that a reader of its models needs, why the shared charge block is read on its own, how a fork keeps a value its merge would lose, and which order of two file writes a stop leaves readable.
tags:
- software
- library-behaviour
- project
sources:
- id: wp8.31-plan
  resource: records/plans/phase-8/wp8.31-the-library-of-models.md
  title: WP8.31 plan, the Grounding of D2 to D5 and the Outcomes of items 3, 5 and 7
generated:
  by: claude-code/0.9.0-alpha.21
  at: '2026-12-22T00:00:00Z'
verified:
- by: process:tests/tier1/api/test_project_stale.py::test_ver119_b_c_an_edit_leaves_stale_the_runs_it_changes_and_its_impact_names_them
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_stale.py::test_ver119_b_what_changes_no_recorded_value_leaves_no_run_stale
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_stale.py::test_ver119_b_a_block_the_models_share_counts_where_every_value_in_it_is_its_default
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_stale.py::test_ver119_b_an_exported_projects_runs_read_the_copys_own_parameter_set
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_forks.py::test_ver119_j_a_value_that_switches_on_a_block_its_source_lacks_is_kept
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_forks.py::test_ver119_j_a_block_set_whole_on_a_fork_reads_back_as_set
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_forks.py::test_ver119_f_a_stopped_tidy_leaves_no_model_whose_source_is_gone
  at: '2026-12-22T00:00:00Z'
- by: process:tests/tier1/api/test_project_library.py::test_ver119_i_the_shipped_models_hold_their_values_run_together_and_are_never_written
  at: '2026-12-22T00:00:00Z'
---

## When a recorded run is out of date, and what a fork of a model holds (WP8.31)

What makes a run stale and what a fork may hold are rules of §5.3.5's and §5.3.1's NOTEs. This concept holds what the
build found under them.[^plan]

### What a run's record leaves out

- **The manifest's `overrides` lists differences, not what the study wrote.** A value that a study, or a sweep's point,
  sets at its model's own value is in no manifest, so the model edited under it would read as a change of the run. The
  study's file and the sweep member's `assignments` name those paths, and the read takes them from there
  [tested: test_ver119_b_c_an_edit_leaves_stale_the_runs_it_changes_and_its_impact_names_them].
- **A run keeps the name its model had.** After a rename, and another model made under the old name, the record alone
  cannot say which model it meant; the project's `renames.yaml`, which no undo rewrites, can
  [tested: test_ver119_b_what_changes_no_recorded_value_leaves_no_run_stale].
- **`charge` counts by its presence.** It is the one optional block that two kinds of model own values in, and it
  switches the charge's stages on by standing in the case, so its coming or going is a change even where each value in
  it is its default, which a comparison leaf by leaf passes over
  [tested: test_ver119_b_a_block_the_models_share_counts_where_every_value_in_it_is_its_default].

- **An export moves a run's record and not its manifest's paths.** The copy's `run.json` names the copy's folder, while
  the manifest's Inputs group keeps the original's paths, so where the project stood is read from the recorded models'
  paths as well as from the record
  [tested: test_ver119_b_an_exported_projects_runs_read_the_copys_own_parameter_set].

### What a fork's merge would lose

- **A default is not always the same as absent.** A fork drops a value equal to what it would read without it. A
  `charge.ph` at its default over a source with no `charge` block switches the block on, so it stays
  [tested: test_ver119_j_a_value_that_switches_on_a_block_its_source_lacks_is_kept].
- **A block set whole is merged key by key.** Each value of the source that the new block leaves out would come back
  through the merge, so the fork writes that value's default
  [tested: test_ver119_j_a_block_set_whole_on_a_fork_reads_back_as_set].

### Two files, and a stop between them

- **A tidy deletes a fork before its source**, and a continuum model before the molecular model it is paired with, so
  a stop between two leaves no model whose source is gone
  [tested: test_ver119_f_a_stopped_tidy_leaves_no_model_whose_source_is_gone].
- **Send back replaces the source before the fork.** A stop between the two leaves the values in both files, and every
  study reads what it is to read; the other order would lose them.[^plan] [verified]

### A shipped model with no flow

`pnp` accepts `numerics.continuation: none` alone, and the key belongs to the study, so no physics model can carry it: a
study over `pnp-nacl` sets it itself [tested: test_ver119_i_the_shipped_models_hold_their_values_run_together_and_are_never_written].

[^plan]: WP8.31's plan, `records/plans/phase-8/wp8.31-the-library-of-models.md`: the *Grounding* of D2 to D5 and the Outcomes under items 3, 5 and 7.
