# Code review wp8.10-3: a sweep's points in Runs, and the queue's places kept

2026-12-12 · PR #835, head `5ff7999e` on base `fa55226d` · scope: the fix of [the second report](wp8.10-2.md)'s two
findings left to the author (§8.2.56 BF8), `git diff fa55226d..5ff7999e` (1 commit, 16 files; the records and the
hand-off note follow in `18e4b788`), against the plan [`docs/plans/phase-8/wp8.10-study-and-the-runs.md`](../plans/phase-8/wp8.10-study-and-the-runs.md)'s
D8, `listed_runs` and `listed_points`, RUL-8.10-7 with its pointer in RUL-8.10-6, WB-45, WB-98, WB-102 and VER-108's
list of rulings · reviewer: `np-reviewer`, Opus 5.5 at low effort, with no `/code-review` hunt as input · status:
completed. It answers the second report's findings 1 (RUL-8.10-7), 2 (`QueuePlaces`) and 6 (accepted, no change).

Checks run: `uv run pytest tests/tier1/test_gui_study_side.py tests/tier1/test_layering.py` (41 passed). No
benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/gui/web/study.py:824`, `src/nanopnp/gui/workbench/suites/study.py:366` | Axis 1 (cost) and WB-98 (a table that reads at a glance). `listed_points` lists every point the queue holds for the study, of every sweep queued this session, and an ended point with its record reads that record (`reached`, `record_quantities`) in `_run_cells` at each read of *Runs*, which follows `RUN_TOPIC` every `POLL_S` while an entry of the study runs. A sweep of a few hundred points makes *Runs* that long and its read that many record reads per tick; the group header keeps the points apart from the study's runs, so the count of the study's runs stays legible. A doubt: not measured, and the study's own records are read the same way | Left to the author: a cap or a fold of the points moves RUL-8.10-7, which lists each point the queue holds. Recommended: accept as is; should a long sweep prove slow, keep each ended point's cells by its `run.json` time, as `QueuePlaces` keeps the places, which moves no ruling |

The fix commits: none. Open: finding 1, with the author.

## Checked and found true

- **RUL-8.10-7.** `queue_sweep` marks each point's entry `point` after `_queued` and before the pump; `listed_points`
  lists the study's points in queue order reversed, the newest first, place 0, by `Entry.label`
  (`sweep_label`, "… point 3 of 5"), with no time in the name. `StudySide.rows` puts them after `listed_runs`, and
  `runs` sets `groups` to *The sweep's points* on them alone, None elsewhere, only where a point stands. A point's
  key is always `entry:<n>`, so `picked` maps a point's queue line onto its row waiting, running and ended; with no
  pick it falls back to the newest of the study's runs, then the newest point. A point's record is read from its
  `run.directory` only once the entry ended, and `RunModel` sets the directory on the `Finished` event before the poll
  sets *done*; the record is in the store's sweep folder, never under `runs/<study>`, so no record is listed twice.
- **A row with an entry and a record.** `run_state`, `_convergence`, `_run_cells` and the "Run picked" form take
  such a row as a record row; `_convergence` draws the entry's live bands first and replays the record after, so a
  point that ended keeps its convergence and rungs (WB-45). `Listed.identifier` is set wherever a record is, so the
  tooltip and the form's identifier follow the record. *Cancel run* still offers itself on a point not ended, as the
  queue's own cancel does.
- **The study's own runs.** `states` and the form's runs line read `listed_runs` alone, so the tree's row says the
  newest of the study's runs' state; `queue_places` and `QueuePlaces` count counted entries alone, so a point's line
  keeps its label and RUL-8.10-6's count is unchanged. Rebuilds and builds are neither counted nor marked `point`.
- **`QueuePlaces`' key (finding 2).** `listed_runs` reads the study's folders through `runs.of` (each `run.json`
  that this version reads), their write times, and of each counted entry `study`, `counted`, `queued`, `number`,
  `ended` and, once ended, `run.directory`. The key holds the folders' names and `run.json` `st_mtime_ns`, a
  folder's arrival, removal or rewrite moving it, and each counted entry's number and status; `queued`, `study` and
  `counted` are fixed once queued, and `run.directory` is set before the status that makes `listed_runs` read it.
  The key holds the project's root, and studies no longer counted drop out of it at each call. The dict is
  replaced, not mutated, so two concurrent reads recount at worst. No input of `listed_runs` is missing.
- **The words (WB-80).** "Its record is not in the sweep's folder." for a point ended *done* with no record found, and
  the header "The sweep's points", are plain, name no identifier and say what is so.
- **The tests.** The two new side tests check the listing, the groups, the picked key across waiting, running and
  ended-with-record, the tree's state and the record's tooltip, then the recount on a status change, a new entry and
  a `run.json` time; core mechanisms, in scope. The first cannot pass on the fallback: with no matching row the
  newest study run, `entry:<run>`, would be picked, not the point. The `Bench.entry` change keeps the older test's
  point uncounted.
- **The records.** RUL-8.10-7's row and holds line, RUL-8.10-6's pointer, WB-98, WB-102, VER-108's list of rulings,
  D8 and the `listed_runs` and `listed_points` bullets, the knowledge concept's two claims with their `[tested]`
  marks and its log line, and the changelog fragment agree with the code.
- **The layering.** `gui/workbench/frame.py` imports `QueuePlaces` from `gui.web.study` in place of `queue_places`,
  the same edge; `test_layering.py` passes.
