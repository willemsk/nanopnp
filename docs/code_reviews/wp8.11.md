# Code review wp8.11: the results file

2026-12-13 · PR #850, head `442f93bb` on base `5f6fb777` · scope: the package's diff, `git diff 5f6fb777...442f93bb`
(18 commits, 27 files; the PR's recorded head `3b572c9e` plus the hand-off and the measures' log), against the plan
[`docs/plans/phase-8/wp8.11-the-results-file.md`](../plans/phase-8/wp8.11-the-results-file.md), VER-109 (a) to (d),
FR-32, §5.3.5 (RUL-8.11-1), §3.1's NOTE on a definition over a solved run, QR-13, VER-92, WB-54, WB-58 and WB-60 ·
reviewer: `np-reviewer`, Opus 5.5 at low effort, with the session's `/code-review` hunt (14 findings, on `442f93bb`)
as input · status: completed.

Checks run, after the fixes: `uv run pytest` over `test_project_results.py`, `test_project.py`,
`test_definitions.py`, `test_results.py`, `test_gui_study_side.py`, `test_layering.py`, `test_public_api.py` and
`test_error_base.py` (76 passed, before the test drop); `test_project_results.py` again after it (5 passed). The new
assertion of finding 2 fails with `transfer.py` at the reviewed head and passes with the fix. Findings 1, 5, 8, 9 and 10
were probed by a scratch script (the move with the project file's write failing, then again; each path, number and
name refused), not by new tests. No benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed
head's.

## Findings

1 to 14 are the hunt's findings, in its order; 15 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/project/results.py:114` | Axis 2 (§5.3.5: an indexed name without its file is a problem; D4: a stop between the writes must not lose or double an entry). The files were unlinked before `_forget` wrote the project file, so a stop or a refused write between left names indexed whose files were gone, which nothing clears and which makes `Project.export` refuse. `_forget` also changed the index held in memory before its write, so a failed write left memory and disk apart. Confirmed | Fixed (`ced74949`): the results file, then the index, then the files; `_forget` restores the index held in memory where the write fails. A stop now leaves files the next opening indexes and the next read finds held, equal. Probed |
| 2 | Important | `src/nanopnp/api/project/runs.py:51` | Axis 2 (D6, §5.3.5: a following entry is the study's newest by its record's time; an export copies `results.yaml` as it is). `_export_runs` rewrites each `run.json` in folder order, so in a copy the newest is the last hash, and a following entry silently evaluates another run. Confirmed | Fixed (`ced74949`): the export sets each copied record's times to the original's (`os.utime`); §5.3.5's export sentence and the changelog fragment say so. `test_ver109_b` asserts each copied record's `st_mtime_ns`; a comparison of `newest_first` orders passed at the head by the hashes' chance, so it would pass for the wrong reason |
| 3 | Important | `src/nanopnp/api/project/results.py:207` | Axis 2 (§3.1's NOTE; the documented `ProjectError`). A run that refuses its own fields under the names given (a `physics.names` collision, or the first run's names over the second) made every definition a problem, then the final `data.definitions(kept)` raised a raw `DefinitionError`; with no definitions it raised too. Confirmed by reading `for_fields`, whose `field_names` and number checks hold for any entries | Fixed (`ced74949`): `definitions` checks the run with no entries first and raises `ProjectError` naming the run's folder; the final call is wrapped the same way |
| 4 | Important | `src/nanopnp/api/project/results.py:290` | Axis 2 (D6; VER-109 (a): the following entry is "the run solved last"). `newest_first` lists each run with a record, a walk stopped before the solve among them; a following entry then resolves to it, `values` raises the `fields(write=True)` error raw and `problems` says nothing. Confirmed by reading | Left to the author, then pulled in as REV-8.11-1 (`28943cb8`): which runs a following entry may follow is D6 and §5.3.5's sentence ("the study's newest by its record's time, `ProjectRuns.newest_first`"). Recommended: follow the newest run that reached its quantities, as `StudyModel.runs` filters, amending §5.3.5; failing that, an unsolved run as a problem of `problems` and its error as `ProjectError` |
| 5 | Important | `src/nanopnp/io/results.py:256` | Axis 2 (§5.3.5: a folder is relative to the project). `_relative` looked for `..` in POSIX parts only, so on Windows `..\..\x` passed and a definition could write a fields file outside the project. Confirmed | Fixed (`ced74949`): the folder is read as a `PureWindowsPath`, which parts at either slash, and refused where it has an anchor (drive or root) or a `..`, alike on every system. Probed |
| 6 | Important | `src/nanopnp/api/project/results.py:271` | Axis 2. A run entry whose study has no run, or does not exist, gives no problem; `values` then says "reads no run yet". Confirmed | Left to the author, then pulled in as REV-8.11-2 (`387a6717`): `problems` lists what §5.3.5 and D6 name, and a study not yet run is a legitimate state of a results file. Recommended: a problem for a run entry naming a study the project does not index, and none for a study with no run yet, with §5.3.5's sentence amended |
| 7 | Important | `src/nanopnp/api/project/results.py:106` | Axis 2 (D4: a comparison that cannot move stays an item). A comparison `ComparisonFile` reads but the results file refuses (on Windows, a rooted run path with no drive) made `write_results` raise, and every results call then failed naming `results.yaml`. Confirmed by reading | Fixed (`ced74949`): each candidate is validated as a `ResultsFile` before it is taken, and one refused stays an item. Finding 5's fix also makes the two checks agree on every path a `ComparisonFile` reads |
| 8 | Nit | `src/nanopnp/post/definitions.py:524` | Axis 2 (D5: a write checks the name). `check_written` passed `r`, `z` and `F`, which every run refuses (`_checked` takes the fields' names, `for_fields` the library's `F`). Python keywords are not refused by a run, and `speed` and `space_charge` only where the run offers them, so those stay a run's problem. Confirmed for `r`, `z` and `F` | Fixed (`ced74949`): refused at the write, with the docstring and §5.3.5 saying so. Probed |
| 9 | Nit | `src/nanopnp/api/project/results.py:78` | Axis 2. On a folder that cannot be written, a read with a comparison waiting raised a raw `OSError`, so no results call worked. Confirmed | Fixed (`ced74949`): the move's `OSError` is logged and the file held is read; with finding 1's order every partial step heals at the next read. §5.3.5 says the comparisons wait while the folder cannot be written. Probed |
| 10 | Nit | `src/nanopnp/io/results.py:131` | Axis 2. `Probe`, `Cut` and `MapGroup.range` took NaN and infinity, which `write_results` then refused as a file that does not read back. Confirmed | Fixed (`ced74949`): `FiniteFloat`, refused at the model. Probed |
| 11 | Nit | `src/nanopnp/gui/web/study.py:159` | Axis 2. `StudyModel.records`' tie order changed from descending to ascending folder names | Refuted: D6 makes `newest_first` the one rule of both shells; `AnalysisModel.choices` already sorted with `reverse=True`, so the Analysis screen's order is unchanged, and `newest_first`'s docstring states the tie order. No clause or test fixes the Study screen's tie order |
| 12 | Nit | `docs/guide/python.md:336` | Axis 1 (`.claude/rules/user-docs.md`, *Verify against live code*). `first` was the newer run and `before` its values, the wrong way round. Confirmed | Fixed (`ced74949`): `newer, older` and `at_newer, at_older` |
| 13 | Nit | `src/nanopnp/api/project/results.py:60` | Axis 1 (§8.4.2, §8.2.11 L4: a dunder method counts as public). `ProjectResults.__init__` had no docstring. Confirmed, though ruff ignores D107 and 98 of 100 `__init__` in `src/` have none | Fixed (`ced74949`): one line |
| 14 | Nit | `specification/03-requirements.md:234` | Axis 1 (CLAUDE.md: update the specification in the commit that changes specified behaviour). Item 4's behaviour (`8394b65c`) and its §3.1 NOTE and §5.3.5 text (`0b6125ee`) are two commits, as the plan's item 5 scheduled them. Confirmed | Left to the author, then pulled in as REV-8.11-3 (`6e89e3ce`): landed history is not rewritten. Recommended: plans put a clause's amendment in the item that builds the behaviour, not in a records item |
| 15 | Nit | `tests/tier1/test_project_results.py:233` | Axis 1 (§8.2.13 N1: a refusal is tested only where it is a numerical or physical gate). `test_ver109_d_a_results_file_of_another_schema_is_refused_naming_the_file` tested the reader's refusal of another schema and its None for no file. VER-109 (d)'s core, a refused file never written over and named, is the facade's test. Confirmed | Fixed (`fdfdbd93`, `test: drop tests outside the test scope`) |

The fix commit is `ced74949` (1 to 3, 5, 7 to 10, 12, 13); the test commit is `fdfdbd93` (15). Findings 4, 6 and 14 were left to the author and pulled in as REV-8.11-1 to REV-8.11-3
(`28943cb8`, `387a6717`, `6e89e3ce`).

## Checked and found true

- **The physics axis.** No weak form, flux, boundary condition, tolerance or gate changes. `values` locates the
  points in nm and reads each definition through `Definitions.at`, as VER-92's `RunData` does. VER-109 (c)'s oracles
  are independent: `2r² + z` is the test's own arithmetic, so a factor of 10⁹ in `r` or `k` would fail, and
  `c_Na*k*r` is checked against `Located.read("c_Na+_mol_m3")` at 10⁻¹² relative with the NaN pattern exact and
  some points held. The second run of a comparison is checked against its own reads and differs from the first, so
  the first run read twice would fail. The tolerance is VER-92's.
- **The move (D3, D4, RUL-8.11-1).** Opening moves nothing; a refused results file raises before any file is read;
  a refused comparison file and a stem that is no item name stay; a stem held, equal, is removed without a second
  entry; a taken stem takes `-2`, then `-3`; `maps` maps to `side_by_side` and `mesh` to `mirrored` with the mesh.
  `write` reads the file held without the move, as §5.3.5's outcome says. `Project.create` makes no
  `comparisons/`, and `_write_comparison` makes its own, so today's workbench still writes one.
- **The definitions (D5).** `reads` and `_closure` give each definition with everything it reads, so a definition
  that reads a refused one is refused with it and named; the rest are evaluated. `set_definition` checks with no run.
- **The file (D1).** The tagged union, the unique ids, the revolution's run entry, the group's data and view rule,
  the range's order and the names of `own` and `shown` match item 1. `write_results` writes only text that reads back
  equal.
- **The layering and the public surface.** `api → io`, `api → post` and `api → sweep` were present; `PUBLIC`, the
  `TYPE_CHECKING` mirror and `cli/reference.py`'s section agree; `test_layering.py` and `test_public_api.py` pass.
- **The records.** §5.3.5, §3.1's NOTE, VER-109, the guide's section (no identifiers, British spelling), the changelog
  fragment and the plan's *Delivered* paragraph agree with the code after the fixes. The plan's item 3, step 5, still
  lists the old order of the move's last steps; it is a delivered plan, and §5.3.5 states no order.
