# Code review wp8.08: Molecular

2026-12-10 · PR #816, head `02e595e6` on base `7d668380` · scope: the package's diff, `git diff 7d668380...02e595e6`
(54 commits, 89 files), against the plan [`docs/plans/phase-8/wp8.08-molecular.md`](../plans/phase-8/wp8.08-molecular.md),
VER-106 (a) to (l), VER-102 (m), VER-103 (l) and (m), VER-48, QR-13, QR-16 and its Appendix A row, ADR-004's
*Plugins*, IF-09, FR-31, FR-34, WB-90 to WB-92, RUL-8.08-1 to RUL-8.08-3, REV-241 and REV-262 in part · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (7 findings) as input · status:
completed.

Checks run: `uv run pytest -n 4 --dist loadfile` over `test_gui_molecular.py`, `test_structure_axis.py`,
`test_gui_screens.py`, `test_gui_viewmodels.py` and `test_gui_solver_process.py` after the fixes (259 passed), with
`NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by `NANOPNP_CHROMIUM`, on the front end built after
the head's last change under `web/`; `ruff` and `mypy` over the files changed. No benchmark, sweep, `gate.sh run` or
`--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 7 are the hunt's findings, in its order; 8 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/tools.py:1656` | Axis 2 (D8: edits are staged "until *Save as variant*"). The staged edits moved from the classic pane to `gui/web/molecular.py:_STAGED`, and the pane's `build_held` now reads them, but `write_variant` never cleared them: after a save, the parent kept the edit as "Not saved yet", offered a second save, and every build of it was held by STAGED_HELD. The side's `_save_variant` clears them. Confirmed | Fixed (`7017dee`): `model.stage([])` once `save_variant` succeeds |
| 2 | Important | `src/nanopnp/gui/workbench/suites/molecular.py:543` | Axis 2 (D7; §8.2.39 AO1: groups in `source.chains` make each group one repeating unit). `_chain` flattened `A+H,B+I,…` to single chains and wrote back the file's chains alone: one click turned seven units into 13 chains that no longer match the point group, and dropped a named chain the file's list lacks. New with the rebuilt side; the classic chips keep groups. Confirmed | Fixed (`7017dee`): a value that holds groups refuses the toggle ("The chains are named in groups, as A+B: change the groups in Chains."), and `_prepare` holds the rows with that reason; a named chain the file lacks stays named after the file's own. Both read the case's value, so a linked variant's rows show its parent's chains |
| 3 | Important | `src/nanopnp/gui/workbench/suites/molecular.py:287` | Axis 2 (VER-106 (e), WB-92; the plan: "the stamp names the colours"). The colours' address took `v` from the structure text's hash and the positive colour. The drawn PDB text holds no charge or radius, so a `charge_change_e` or `radius_scale` edit, or an edit list behind *Changed*, kept the address, and `view.ts`, which now loads only where the document or its files' names change, kept the old colours. Confirmed by reading `molview.structure_text` | Fixed (`7017dee`): `v` is the structure's stamp and a hash of the annotation's rows, which the read already computed; the rows carry the positive colour, so a change of the charge colours still reloads |
| 4 | Important | `src/nanopnp/gui/web/molecular.py:122` | Axis 2. `_STAGED`, like `_DRAFTS` (which predates the package in `tools.py`), is keyed by project and model name for the server's life, so a model deleted and made again under its name outside the workbench inherits the staged edits, and its build is held. Confirmed as stated; neither workbench deletes, renames or creates a molecular model today (the plan's grounding: "The workbench creates no model"), so the case needs the file changed outside the server. The form lists the edits with *Remove*, and the held build names the remedy | Left to the author. *Recommendation:* a review item for WP8.17, which adds the new-model action: clear the `_STAGED` and `_DRAFTS` entries, and the side's look, edit and dismissed warnings, wherever the workbench creates, renames or deletes a model. Keying by the model file's identity is no small edit: each write replaces the file |
| 5 | Nit | `src/nanopnp/gui/workbench/suites/molecular.py:621` | Axis 2 (D2: a linked variant's and a PQR model's first forms are held). `_take` and `_write`'s structure-file branch copied the file into `inputs/` before `_source` refused a linked variant or a PQR model. Confirmed | Fixed (`7017dee`): both call `_unlinked(model, "prepare")` before `inputs.add` |
| 6 | Nit | `src/nanopnp/gui/workbench/suites/molecular.py:694` | Axis 2. `_look` stored *Find a residue*'s text before `_found` refused it, so a refused `GLU 999` stood in the box beside the earlier pick. Confirmed | Fixed (`7017dee`): the key is found first, then the text and the pick are set together |
| 7 | Nit | `src/nanopnp/gui/web/molecular.py:4` | Axis 1 (§8.4.2: a module's docstring is one line, with no history; identifiers live in test names and commit messages). The docstring named "WP8.08's D1" and the move's history. Confirmed | Fixed (`7017dee`): one summary line |
| 8 | Nit | `tests/tier1/test_gui_solver_process.py:150` | Axis 1 (§8.2.13 N1, N5: "CLI and GUI wiring"). `test_a_build_whose_child_is_still_spawning_is_not_taken_for_one_that_stopped` tests the workbench's poll of a build's child while the queue spawns it; a miss shows as a stopped build, not a silent wrong answer, and the stage walk itself is untouched. Confirmed | Fixed (`20a956f`): dropped; the fix it covered, `SolverProcess.ended`, stays |

The test commit is `20a956f` (8) and the fix commit `7017dee` (1 to 3, 5 to 7). This report is its own commit.
Open: the staged edits' and drafts' lifetime (4), left to the author.

## Checked and found true

- **The physics axis.** No weak form, flux, boundary condition, tolerance or gate comparison changes.
  `SymmetryGateError` gains `criterion` and `numbers`, as `GeometryGateError` has, and each of the eleven raises
  keeps its message and comparison. The numbers are the compared quantities in the units their names state:
  `gap_deg` and `error_deg` from the record, `angle_error = |angle − nominal|`, `tilt_deg` against
  `ORIENTATION_LIMIT_DEG`, the displacement and its budget (`DISPLACEMENT_BUDGET_NM`, `CAVITY_BUDGET_NM`), the
  coverage as planes open of planes against `COVERAGE_FRACTION`, and the convergence's iterations, turn and move.
  `checks._planes_needed` gives `max(2, ⌈limit·planes⌉)`, which is the gate's `coverage ≥ 0.5` in planes and the
  two planes a line needs in `channel_axis`. The VER-48 test raises all seven by the existing fixtures and holds the
  measured number to the record's exactly; a wording that lacked a number would return None, which its last
  assertion catches.
- **RUL-8.08-2.** `checks.CHECKS` words the seven; the drift, no named check, keeps the library's message under
  "The build of the ensemble stopped"; the convergence check links no value and asks for a report.
- **RUL-8.08-3.** The look's `background` and `charges` are None until View sets them; *As in the settings*
  writes `settings` and the look follows the setting again; the bar's stops and the annotation take the same
  reversed table for a positive blue.
- **WB-21.** The degree is written against its number, and the design document's WB-21 says so.
- **D1, the move.** The classic pane's readout, warnings, draft, estimate and save call `gui/web/molecular.py`;
  the moved functions are unchanged but for the degree's unit symbol, which `measure` still renders with its sign.
- **The layering.** `gui/web/molecular.py` and `suites/molecular.py` import no NiceGUI and no backend;
  `physics/` is untouched.
- **The tests.** VER-106's twelve, VER-102 (m)'s four and VER-103 (l), (m)'s seven are the clauses' assertions,
  each separate; the edits of `test_gui_continuum.py`, `test_gui_physics.py` and `test_gui_views_map.py` follow the
  views' new class and the molecule's blobs, and weaken nothing.
- **The records.** VER-106, VER-102 (m) and VER-103 (l), (m) stand in the specification; WB-90 to WB-92 in the
  design document; RUL-8.08-1 to RUL-8.08-3 have their lines in the holds file; QR-16's Appendix A row names
  Molecular. REV-241 and REV-262 read `accepted` with their notes of what is fixed in part; REV-8.08-1 and
  REV-8.08-2 `deferred`, to WP8.17 and WP8.09.
