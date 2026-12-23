# Code review wp8.29: the sweep's generators and the cluster script, the plan's review

2026-12-23 · PR #1030, head `7965f62` · scope: the plan
[`docs/plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md`](../plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md)
and its amendments (VER-123, the traceability matrix's rows of FR-24, FR-25 and FR-31, WB-144, WB-145, the ruling
record and the Phase 8 plan's WP8.29 entry), against `SPECIFICATION.md`, RUL-8.29-1 to RUL-8.29-3, RUL-P8.4-12, the
inherited plan of WP8.28 and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on
the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Fable 5.2 at high, the author's
choice · status: completed.

Checks run by the fixer: each finding read against the code at `7965f62` (`cli/sweeping.py`'s `_sweep`, `_sweep_run`
and `register`; `api/sweep.py`'s `run_plan`, `_pool`, `_Workers` and `run_point`; `sweep/document.py`'s `Axis`,
`SweepDocument`, `loads_sweep` and `load_sweep`; `sweep/run.py:MemberResult`; `gui/web/runs.py`'s `write_sweep`,
`_write_sweep` and `queue_sweep`; `gui/web/study.py`'s `parsed`, `sweep_rows`, `written_axes`, `axes`, `axis_paths`,
`_texts`, `planned` and `_plan`; `gui/workbench/suites/study.py`'s `_rows`, `_write_rows`, `_mode`, `_add_axis`,
`_axis`, `_sweep_held`, `_current`, `_Form._sweep`, `_plan_lines` and `_sweep_lines`; `gui/workbench/follow.py`
whole; `io/runs.py`'s `StageRecord`, `RunRecord`, `held_record` and `write_record`, and its three callers;
`pipeline/run.py`'s `RunResult.record` and `write` and the stage's record; `io/store.py:Store.run_directory`;
`solve/stage.py`'s artefact summary and `solve/continuation.py`'s; `api/project/studies.py:_timed`;
`api/project/runs.py`'s `_finished` and `_redirect`; `api/project/inputs.py`'s `add`, `linked` and `embed`;
`examples/05-clya-reference/render_slurm.py`; §5.3.3's NOTE on the run record). Two probes: in Pydantic 2 a value
that an `after` validator puts into the instance's `__dict__` leaves `model_fields_set` as it was, and `model_dump`
with `exclude_defaults` then writes a worked-out origin and drops a declared 0; Slurm's `slurm.conf` and `sbatch`
pages give `MaxArraySize` 1001 by default and the largest task index as one less. The plan's words counted by
section. No test and no gate: the land gates the tree.

## Findings

All ten are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the code.
None changes a ruling. Before the fixes the main session put the reach of RUL-8.29-2 to the author, since findings
4 to 6 concern the linked CSV in the workbench: the author kept both ways everywhere (RUL-8.29-4), so all three are
fixed and none is dropped with the link.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 257; item 6; D8 | The shell script ran each wave as `seq … \| xargs -P … nanopnp sweep run --index {} \|\| true`. GNU `xargs` hands out no further item once a child dies of a signal, and `\|\| true` hid it, so one killed member lost the rest of its wave. Confirmed: `xargs` is the plan's own choice, and `api/sweep.py:_Workers` already runs a killed point again | Fixed: the script runs each wave by one `nanopnp sweep run --wave k --workers "$WORKERS"`, keeps a failing wave's code, goes on, collects, and exits with the code kept (D8, item 6). VER-123 (h) asserts a line per wave, no `xargs` and the kept code, and names `tests/tier1/api/test_killed_workers.py` for the dispatch |
| 2 | Important | Line 64; D8 | One array per wave, `--array=0-<size − 1>`, is refused by Slurm above `MaxArraySize`, 1001 by default, and D4 makes a sample one wave. Confirmed | Fixed: a wave is cut into arrays of at most `--array-size` tasks, 1000 by default, each with its own `WAVE_FIRST`. **Decided here:** every array follows the one before by `afterany`, a wave's own arrays too, and not side by side as proposed, so that at most `--concurrency` points run at once throughout and one chain holds the order; the cost is a few idle slots at each array's end. VER-123 (h) asserts the cut, the offsets and the chain |
| 3 | Important | Line 170; D2; item 10 | A first value chosen as a generated axis's origin did not stick: `_write_sweep` dumps with `exclude_defaults`, which drops `origin: 0`, and would write a worked-out default as if declared. Confirmed by the probe, both ways | Fixed: `Axis.written()` gives an axis as a file writes it, with `origin` where it was declared, 0 included on a generated axis, and never the default worked out; the form and `nanopnp sweep import` both write through it, and the form passes an origin only where the file declared it or the user chose it (D2, items 1, 3 and 10). VER-123 (a), (d) and (j) assert origin 0 and an origin not chosen |
| 4 | Important | Line 81; D5; item 11 | A sweep whose linked CSV is gone or refused read as a sweep with no axis, with no reason, and no write of the form could repair it, since `_write_sweep` loads the standing file first. Confirmed | Fixed: a sweep file can be read with its CSV unread (`read_linked=False`). The form shows the linked axis by its file's name with the reason, holds *Run sweep* and *Copy into the sweep*, and lets another CSV be imported or the axis removed; `_write_sweep` reads the standing file unread (D5, items 3 and 11; WB-144). A sweep file that loads in neither read now says why, where it showed `No axis yet.`. VER-123 (d) and (j) assert each |
| 5 | Important | Line 278; item 11 | `written_axes` builds `Axis(...)` with no validation context, so a linked axis named `../inputs/<name>` was refused before the write. Confirmed | Fixed: `written_axes` takes `beside`, the sweeps folder, and builds a linked axis by `Axis.model_validate(..., context={"beside": beside})` (the grounding, items 10 to 12). VER-123 (j) asserts a CSV of `inputs/` and one outside the project |
| 6 | Important | Line 141; item 11 | An open Sweep did not follow its linked CSV: `follow.py:_read` stamps no file outside the project, and a file of `inputs/` names Molecular's topic, not Study's. Confirmed | Fixed: `_read` stamps each CSV a sweep file names under a new kind, `points`, whose topics are Study's and the files'; it is a kind of its own and not `sweep-file`, as proposed, so that a CSV in `inputs/` still names the files' topics (item 11, `gui/workbench/follow.py`). VER-123 (k) asserts the topic for a CSV in `inputs/` and one outside, in `tests/tier1/gui/test_gui_follow.py` |
| 7 | Important | Line 255; item 6; D8 | The collecting job was a bare `sbatch --wrap`, without the directives, the working directory or a log path, so a cluster that asks for an account refused it after every array was accepted. Confirmed | Fixed: the collecting job is a third script, `<stem>.collect.sbatch`, with the member's working directory, time and directives, a job name and a log of its own, and its paths quoted (D8, item 6). VER-123 (h) asserts the lines and a path with a space |
| 8 | Important | Line 146; D7; item 5 | The command line's estimate read members under the store's `sweeps/` alone, and `sweep plan --directory` writes the plan and its members elsewhere, as example 05 does. Confirmed | Fixed: `store_times` also reads the directory the plan is written to, once where it is one of the store's (D7, item 5). VER-123 (f) and (h) assert it |
| 9 | Important | Line 63; D7; item 5 | A study or sweep run again lost its estimate: the run lands in its earlier folder and writes `run.json` over with every stage cached, as §5.3.3's NOTE says. Confirmed; the stored artefacts hold no build time but the solve's ladder, so the times cannot be recovered from the store | Fixed, by keeping them. **Decided here:** a record written over an earlier one keeps, for each stage it took from the store, the time that record held for building the same key (`StageRecord.built_seconds`, by `io/runs.py:carried`); the key is optional, so the schema identifier stands and older records read. `ProjectStudies._timed` reads the same time, so *Before the run* and the estimate agree. *Run the study once* is said only where no finished run is read; a study run again before this package is told that no run on record holds a time (D7, item 5, which amends §5.3.3's NOTE). VER-123 (f) and (g) assert a run made again and both sentences |
| 10 | Important | Line 276; D9; item 10 | *Sample* took the least and the greatest of a row's values, undefined for a row of models or words, and a logarithmic scale over a minimum of zero or less was not settled. Confirmed: `axis_paths` offers models, values and variables | Fixed: *Sample* is refused, naming the row, where a row holds a value that is no number, and *Add axis* offers there only what takes a number; a logarithmic range over a minimum of 0 or less, and a recipe its row cannot give, are refused at the field in words, nothing written (D9, items 10 to 12). VER-123 (j) asserts each |

**What the fixes moved besides.** The author's confirmation is RUL-8.29-4, and the plan's open question and its
In brief's *Your call* are closed. Item 3 gains `sweep/plan.py` and `linked_files`, which items 7 and 11 read a
sweep's CSVs through, so a CSV that is gone refuses no listing of a project's inputs. Item 5 gains `io/runs.py`,
`pipeline/run.py`, `api/project/studies.py` and `tests/tier1/pipeline/test_run_record.py`, and item 11
`gui/web/runs.py`, `gui/workbench/follow.py` and `tests/tier1/gui/test_gui_follow.py`. A row of one value set to a
recipe now has its start: 0.5·v and 1.5·v in two steps. The Phase 8 plan's entry says that the shell script runs
over `--wave`. D11's estimate rose from 565 to about 685 minutes, and the build stays serial: lanes would save under
a quarter, and both would write §5.3.4.

## The words

With the fixes the plan holds 7,716 words against a target of 3,500: 1,842 in the grounding, 1,967 in the
implementation details and 3,907 in the rest; before the review it held 5,725, with 1,258, 1,203 and 3,264. The ten
fixes added about 1,990 words: 580 of grounding facts on code the plan had not read (the form's read of a file that
does not load, the follow, the run record and its writers, the dispatch of a wave), 760 of steps (the three Slurm
texts, the record's kept time, the unread read, the form's refusals) and 640 of decisions and verification rows.
The counts stand over the targets by RUL-p988-3: each added line is a choice that affects correctness, a required
check or a grounding fact, and none repeats another plan. The In brief holds 261 words. Open: none.
