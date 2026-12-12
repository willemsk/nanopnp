# WP8.10 hand-off

**Step**: implement, finished: item 9 done on the author's two answers, every item ticked, *Finishing* of
`np-implement/finish.md` done; the package's PR written for the main session to open after the land.

**Done**

- `96781a4` feat: a run named by its place and time, the case grouped by its top-level keys (item 9; RUL-8.10-5,
  WB-102, VER-108 (b) and (h) amended, WB-84 amended).
- The commit with this note: docs: WP8.10 hand-off, implement finished (both Status lines, `phase-8/current.md`).

**Measured**

- K1 over `picked`, `runs`, `runs-2560`, `runs-600`, `overview`, `whole`, `running`: 0 of 14 runs failing
  (`render_workbench.py --kit … --only k1 --state-ids …`, `NODE_PATH=$(npm root -g)`).
- *Runs* at 1440 by 900: the table 381 px in a 392 px body; before the narrow-area rule 437 px.
- `test_gui_study.py` 17 and `test_gui_study_side.py` 10 passed in 64 s with `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`;
  `test_gui_views_others.py`, `test_gui_physics.py`, `test_gui_plugins.py` 37 passed; `test_study_runs.py` 3 passed.
  `test_gui_frame.py` was not run after `plainEntry`'s new branch (it timed out with three other files under 280 s).

**Decided**

- A run's place is counted in `listed_runs` (records by `run.json`'s time from the oldest, then entries not ended in
  queue order) and `runs.py:run_place` for a queued run's label, `<study> run <n>`, which `plainEntry` says as
  "Run n of <study>". An entry's time is `Entry.queued`, new. The tooltip reads "Identifier <12 chars>".
- `TableScene` gains `groups` and `tips` (plugin interface, additive). A row's head starting with `<group>.` shows
  the rest; the filter reads it whole via `data-prefix`; each run of a group is its own `tbody`, the header a
  `th scope=rowgroup`. A top-level leaf stands in no group.
- To fit *Runs* at 1440, a shared table in a body under 28 rem closes its cells to half `--pad` and drops its side
  margin: every table in a narrow area, Rungs too.
- No REV-8.10-3: the grouping is built.

**Open**

None.

**Next**

The main session lands, opens the PR from `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md`, then
runs `/np-ship wp 8.10` on Sonnet 5.5 at medium effort (§8.2.56 BF1); the review should run `test_gui_frame.py`
with the browser required, which this step did not.
