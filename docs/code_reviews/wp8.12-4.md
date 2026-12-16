# Code review wp8.12-4: the tree of results, the pull-ins at the ship

2026-12-16 · PR #876, head `f4108ae` on base `fd0b1aa` · scope: `git diff fd0b1aa...f4108ae`, items 20 to 23
(`7c8b090`, `1a1a4c5`, `3b288ca`, `9458838`) of the plan
[`docs/plans/phase-8/wp8.12-the-tree-of-results.md`](../plans/phase-8/wp8.12-the-tree-of-results.md) (D19 to D23;
RUL-8.12-12 to RUL-8.12-15), with the records commit `ddb66c0` (item 25) read against the code as built ·
reviewer: `np-reviewer`, Opus 5.5, with no `/code-review` hunt leads · status: completed.

Checks run: `uv run just web` (Biome, `tsc` and the build); `uv run pytest -n auto --dist load` over
`tests/tier1/test_gui_analysis_side.py`, `test_project_results.py`, `test_gui_scenes.py` and `test_gui_history.py`
(170 passed, 1 failed; see *Observed* below); with `NANOPNP_REQUIRE_BROWSER=1` and the installed headless Chromium,
`tests/tier1/test_gui_analysis.py`, `test_gui_views_others.py` and `test_gui_views_map.py` (92 passed);
`uv run pytest -m records` (3 passed). No benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the
reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Medium | `web/plugins/views/table/view.ts:463` | Axis 2 (RUL-8.12-15, WB-21; VER-112 (k)). *Probes*' r and z cells are filled with `Look.text`, which item 23 made write a raised power of ten. In the *powers* style every cell then reads, for example, `−2.5 × 10⁻¹` (before item 23, `-2.5e-1`); in either style a coordinate below 10⁻³ nm reads `10⁻⁴`. `edit` sent the text with only U+2212 replaced, so a cell edited in place, such as `−2.5 × 10⁻¹` changed to `−3.5 × 10⁻¹`, reached `_finite` as `-3.5 × 10⁻¹` and was refused. RUL-8.12-15 asks that the box be "read as typed", and D22 gives the reason that "every reader parses ASCII". This is a regression from item 23. Confirmed | Fixed: `typedText` sends a cell's U+2212 as U+002D and a raised power `m × 10ⁿ` (or `10ⁿ` alone) as `men`, in the same way that `map/view.ts:shownValue` reads a bar's end. WB-21 now says that a table's number cell sends a raised power in `e` notation. Checked by hand on the shown forms. VER-112 (k) and VER-103 (m) still pass. No new test was added: the browser test types a plain number, and adding a style switch to it would widen the test beyond the plan's |
| 2 | Low | `tests/tier1/test_gui_analysis_side.py:689`, `:710` | Axis 2 (VER-112 (h), as amended by item 22: "each of these steps is named by what it did to which node"). The step-name test at `:965` runs over `WRITES`, which does not hold the run turned in 3D or the material's opacity and colour. Clause (h) lists both, and D21's table names them (`Revolution <id> added`, `Plot group <id> changed`). Their own tests checked only that the step exists, so a wrong name for either step would pass. Confirmed | Fixed: each test now asserts its `Step.label` (`Revolution <id> added`; `Plot group turned-map changed`) on the step it already records. No test was added |

## Checked and found true

- **Item 20 (D19; RUL-8.12-12; §5.3.5; VER-112 (e)).**
  - `ProjectRuns.member` reads a relative folder under the sweep. It reads an absolute folder whose parts end in
    `runs/<folder>/<run>` as the project's own run of that place where `held_record` reads one. Any other folder is
    read as written. This matches D19 and the amended §5.3.5 sentence.
  - The four readers named by D19 call `member`: `ProjectResults.runs_of`, `_points` (now taking the project), the
    `global` read's member tuple, and `gui/web/analysis.py`'s `RunChoice`. No other reader in `src/` joins a member
    folder to the sweep. `cli/validating.py` and `gui/solver.py` read a fresh sweep's own members.
  - `_moved_sweeps` runs after `sweeps/` is copied into the partial folder. It rewrites a member's directory only
    where it resolves under the original root and the copy holds that run's `run.json`, so a run left out of the copy
    or a folder outside the project is kept.
  - Member records are rewritten by `MemberResult.write` through `member_from_row`. `row()` round-trips every key,
    and `elements` is kept where present.
  - The dataset is rewritten as `collect` writes it, `canonical(...) + b"\n"`. It carries no hash over its rows (only
    `plan`), so nothing else goes stale.
  - The new import edges from `api/project` to `sweep/` already existed (`results.py`, `storage.py`).
  - The test exports, deletes the first copy, then moves the second. Read as written, the members would name a
    folder that no longer exists, so the test cannot pass by reading the original.
- **Item 21 (D20; RUL-8.12-13; §5.3.5; VER-112 (b)).**
  - `_taken` starts a stem `shown` at `shown-comparison`. `_reserve_shown` runs in `read` after `_move_comparisons`,
    under the file's lock. It renames a non-run entry `shown` to the first id that is free of both entries and
    groups, together with the map group of that id and every group's `data` (list or single).
  - `RevolutionNode.of` must name a run entry, so it cannot point at a non-run `shown`. Probes and cuts name no
    entry.
  - Each rename logs a warning in plain words, with no identifier. `_entry_of` counts `SHOWN` as held. The other
    creators of entries (`comparison-<n>`, `<entry>-3d-<n>`, the defaults' sweeps by folder name, which `add` skips
    where held) cannot make `shown`.
  - The three tests check the file comparison, the held entry with two groups, and the defaults written afterwards.
- **Item 22 (D21; RUL-8.12-14; WB-107; ADR-004; VER-112 (h)).**
  - `Context` is built for each write in `app.py:install`, so `steps` cannot carry a name into a later write.
    `Recording.__exit__` takes `label or steps[-1]`, so `meso.py:_traced`'s own label still wins.
  - Every write of `AnalysisSide` names its step, and the names match D21's table entry by entry. This includes the
    writes that bypass `_write` (`set_definition` in `_add`, `_act_definition`, and `set`'s definitions branch).
  - `_set_said` runs before the setter. For a data key it raises the same `InvalidValueError` that `_set_data`
    would raise, so only the wrapper differs, and `refused` keeps an `InvalidValueError`'s words.
  - The entry delete now finds its node through `_entry`, which refuses a missing key with the same words as before.
  - `docs/guide/plugins.md` documents `context.named`, with no internal identifier.
- **Item 23 (D22, D23; RUL-8.12-15; WB-21).**
  - `science` moved unchanged into `numbers.py`. `_power` writes its form with the mantissa's trailing zeros
    stripped. `shown` replaces the minus on every branch that writes a number, and leaves text that is no number as
    it is.
  - `Form.tsx:shownNumber` shows U+2212 for a number box, and `TypedControl` sends it back as U+002D. Text fields are
    sent untouched.
  - `endShown` reads `m × 10ⁿ` and `10ⁿ`. JavaScript's `\s` matches the thin spaces. A prefixed end such as
    `−4.2 GV` falls back to the former strip.
  - `ion_label` replaces `plane.ion_text`'s former body with the same rule (one digit at most before the signs).
    `quantity` labels a concentration with it, and record keys are unchanged (IF-09's `mol_m3` guard untouched).
  - The browser tests that read a box's value now map U+2212 back before parsing. This adapts them to the new display
    and keeps every check.
- **Test scope and naming (§8.2.13 N1).**
  - The new tests in `test_project_results.py` and `test_gui_analysis_side.py` are VER-112 (b), (e), (h) and name
    the silent failure each catches.
  - The three new tests in `test_gui_scenes.py` carry no VER identifier, as the plan's outcome records. They guard
    the text-to-number round trip that the map's bar and the table's cells now parse back (finding 1), so they are
    kept as a core mechanism rather than display alone.
- **Records (`ddb66c0`).**
  - The changelog's *Added*, *Changed* and two *Fixed* lines, the guide's workspace, Analysis and results-file
    paragraphs, and REV-8.12-4's "second point fixed in part" all describe the code as built.
  - Appendix A's FR-32 row gains VER-112 (b), (e), (h), WB-107 and RUL-8.12-12 to RUL-8.12-14.
  - The history record's cells and holds name the clauses each item amended: §5.3.5, VER-112 (e) for RUL-8.12-12;
    §5.3.5, VER-112 (b) for RUL-8.12-13; WB-107, ADR-004, VER-112 (h) for RUL-8.12-14; WB-21 for RUL-8.12-15.
  - REV-8.12-3, REV-8.12-5 and REV-8.12-6 are `fixed`, and each resolution names the code that fixes it.

## Observed, not from this diff

`test_ver112_b_the_shown_run_follows_the_newest_run_whichever_study_solved_it` failed once under `-n auto` at
`test_project_results.py:455` (the shown run read the first run, not the second). It passed alone and in a second
parallel run of the file. The test and `ProjectRuns.newest_first` (ordered by the record's `mtime`) predate this
diff, and items 20 and 21 touch neither. It is recorded here and not filed, since it did not reproduce.
