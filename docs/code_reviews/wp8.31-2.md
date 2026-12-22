# Code review wp8.31-2: the library of models, the package's review

2026-12-22 · PR #960, base `8edea98c`, head `a9d02c09` · scope: `git diff 8edea98c...a9d02c09`, against the plan
[`docs/plans/phase-8/wp8.31-the-library-of-models.md`](../plans/phase-8/wp8.31-the-library-of-models.md), FR-25, FR-32,
FR-38, FR-39, FR-50, QR-13, VER-119, VER-111 (a), §5.3.1's and §5.3.5's NOTEs, §8.2.17 S11, §8.2.39 AO3, WB-107, WB-130,
WB-134 to WB-137, WB-139, RUL-P8.6-1, RUL-P8.6-2, RUL-P8.6-4, RUL-8.27-2 and RUL-8.31-1 to RUL-8.31-4 · reviewer:
`np-reviewer`, Opus 5.6, with the `/code-review` hunt's ten leads · status: completed. The plan's review is
[`wp8.31.md`](wp8.31.md).

Checks run: every changed module under `src/` read against D1 to D10; every `set_value` and `set_values` call under
`src/nanopnp/gui/` read for a `None` that means a default; each shipped physics model compared with `choose_physics`
applied to `epnp-ns-nacl`; every new test against the test scope. Each fix's test was run on the reviewed head's `src/`
and failed there, but for the update of a renamed source, which a probe reproduced. Tests run, all passing with the
fixes: `tests/tier1/api/`, `tests/tier1/cli/`, `tests/tier1/gui/`, `tests/tier1/architecture/`,
`tests/tier1/validation/test_error_base.py`, `-m records`, and the browser suites
`tests/gui/suites/test_gui_physics.py` and `test_gui_continuum.py` (31 passed). No benchmark, no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 10 are the hunt's leads, in its order; all ten are confirmed, the
fifth in part.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/project/runs.py:398`; specification axis (§5.3.5's NOTE; FR-50, FR-32; VER-119 (b)) | `_place` found the project's earlier folder from `record.directory` alone, which an export rewrites, while the manifest's Inputs group keeps the original's paths; a copy's run was judged by the original's parameter set. Confirmed: an edit of the copy's set left no run stale | Fixed in `f25a0c44`: the earlier folder is read from the recorded models' paths too; the test exports a project |
| 2 | Important | `src/nanopnp/api/project/models.py:1040`; specification axis (§5.3.1's NOTE; VER-119 (e)) | `send_back` read the emptied fork over the source not yet replaced, so a fork whose own range holds its value and not the source's was refused at the write and not in the preview. Confirmed | Fixed in `f25a0c44`: the fork reads the same values before and after, so it is checked as it stands, in the preview too, and not again when emptied |
| 3 | Important | `src/nanopnp/api/project/models.py:875`; specification axis (§5.3.1's NOTE) | A range narrowed on a source left a fork that inherits the list refused, with every study naming it. Confirmed, and wider than the lead: a value set in the source, or sent back to it, does the same to a fork that holds its own range | Fixed in `f25a0c44`: every checked write of a source, and a send back with its preview, refuses an edit that leaves a readable fork refused, naming it; the NOTE and VER-119 (j) say so |
| 4 | Important | `src/nanopnp/api/project/models.py:411`; physics axis (D4; VER-119 (d)) | `choose_physics` on a fork passed a default of none as a removal, so a source's `trans_concentration_M` refused the choice or came back. Confirmed | Fixed in `f25a0c44`: `set_values` takes `defaults`, and a fork holds `null`; `take_update` and the workbench's Undo of a chosen model had the same gap and are fixed with it |
| 5 | Important | `src/nanopnp/gui/workbench/suites/physics.py:393, 416, 496, 520, 541, 551`, `continuum.py:627`, `meso.py:1328`; physics axis (D4: a caller that removes a value to mean its default writes the default there) | A preset or a cleared field on a fork was refused, or read the source's value, so corrections switched off stayed on. Confirmed for Physics, Continuum and Meso. **Refuted** for Molecular's `_write` and `_chain`: `_unlinked` refuses both on a linked variant before either writes | Fixed in `f25a0c44`: each call writes through `defaults` (`served.py:write_value`); a field with no default is refused by a sentence naming the source |
| 6 | Important | `src/nanopnp/cli/models.py:146`; standards axis (D10) | `nanopnp model stale` called `relative_to` unguarded and ended in a `ValueError` for a run outside the project's folder. Confirmed with a linked `runs/` | Fixed in `f25a0c44`: such a run is listed by its whole path |
| 7 | Important | `src/nanopnp/api/project/runs.py:238`; specification axis (VER-119 (b)) | `_listed_by` compared a resolved path with unresolved ones, so a run behind a linked `runs/` had no study, and a value its study writes read as the model's. Confirmed | Fixed in `f25a0c44`: both sides are resolved, which gives `results.notebook` its study again |
| 8 | Important | `src/nanopnp/api/project/runs.py:441`; specification axis (§5.3.5's NOTE) | A model file a study names outside the project was looked up by its stem among the project's models: missing, or another model. Confirmed | Fixed in `f25a0c44`: such a file is read where the run recorded it, and counts for no model of the project in `impact`. A recorded file in a folder shaped as a project's is taken for the project's own once moved, unless it stands there still with no project file above it |
| 9 | Important | `src/nanopnp/api/project/library.py:203`; standards axis (D6) | A name the user's library indexes whose file was removed by hand could be neither saved nor replaced, and the refusal spoke of the project. Confirmed | Fixed in `f25a0c44`: the name is free, and the model saved is version 1 |
| 10 | Important | `src/nanopnp/api/project/problems.py:115`; specification axis (D4) | A study's value read by a fork from its source could not be reset. Confirmed | Fixed in `f25a0c44`: the fork holds the default and the source keeps its value for every other study |
| 11 | Doubt, minor | `src/nanopnp/api/project/library.py:356` (`_source`); specification axis (FR-50; RUL-8.31-3) | A source renamed in its library ended the offered update without a word, though the library's own `renames.yaml` names it | Fixed in `fede0945`: `_source` reads `now_named`; the NOTE and VER-119 (h) say so |
| 12 | Doubt, low | `src/nanopnp/pipeline/run.py:608` (`_moved_case`, unchanged by this package); specification axis (§5.3.5's NOTE) | A project both moved and with its `runs/` linked elsewhere: `read_run` seeks the project above the run's resolved folder, finds none, and leaves the case's inputs at the old place, so each run that reads one is stale. Seen while testing finding 7; either alone is right | Fixed for stale runs in `cb2e6725`, reviewed 2026-12-22 on `0b0dfa56...cb2e6725`: `ProjectRuns` moves the recorded case's inputs itself, from the folders the run recorded, since a record written behind a link names the link's target. Two gaps of that fix are closed in `bd0cac4e`: a link whose target is itself named `runs` still left the moved project's runs stale, and so did a run whose models all stand outside the project while its study names the project's parameter set. There the store the record names now gives the earlier folder; with `store/` linked too, such a run still reads stale. **Left to the author** as [REV-8.31-1](../project/review/REV-8.31-1.md): `read_run`'s other callers (`open_run`, `Session.read`, `gui/render.py`, `validation/runs.py`) still read such a run's inputs at the old place. Confirmed by a probe: `open_run` refuses, naming the file missing there. Where the old folder still stands, its files are read without a word (from the code). *Recommendation:* a chore that moves `ProjectRuns._earlier` beside `read_run`, which then takes the project's folder from each caller that knows it |

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped. VER-119 or the plan's decisions name each new one; the two on a
  refused `fork_for_study` and a refused `send_back` assert that two files are written both or neither, the mechanism D5
  and §5.3.1's NOTE state, and the command line has one smoke test. The changed line of
  `test_ver114_f_measured_files_residuals_…` moves the compared point off a cancelling sum at the same tolerance.
- **Users, the unused and the tidy (D1, D5; VER-119 (a), (f)).** `delete` and `tidy` refuse from one list; `unused`
  closes over forks and pairings; forks go before their source and a continuum model before its molecular one.
- **Staleness (D2, D3; VER-119 (b), (c)).** The rebuilt case takes the study's values from the overrides, the study's
  file and the sweep point's assignments, at the recorded values; no read of a model raises; `impact` with values edits
  in memory and writes nothing.
- **Forks (D4; AO3; WB-136).** One level, read each time, merged as a study merges; a fork's own input paths are made
  absolute beside its own file.
- **The library (D6 to D9; RUL-8.31-1 to RUL-8.31-3).** A refused take, save or update puts back inputs, items and
  index; `update` compares the source with the values as taken, never with the project's; no call opens the presets to
  write.
- **The presets (D8; PHY-20).** Permittivities 20 and 3.2; `pnp-nacl` and `pnp-ns-nacl` differ from `epnp-ns-nacl` with
  its corrections off by exactly what `choose_physics` writes; the guide calls the starter pore a toy geometry.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** No new dependency, no import of a backend, no physics in
  `cli/` or `gui/`; no coefficient in Python.
