# WP8.10 hand-off

**Step**: implement, items 1 to 4 done; the compaction checkpoint ticked. Item 5 is next.

**Done**

- `b067771` feat: the seam of Study's plugin: show-tool, ask and an entry's tool (item 1)
- `9bf1d38` feat: the host shows a tool, asks first and makes a study (item 2)
- `77389dc` refactor: Study's logic shared by both shells, with even ticks and plain words (item 3)
- `39e824d`, `897d286`, `de46fc6`, `6fc53f6`: items 1 to 4 ticked

**Measured**

- `test_gui_frame.py`, 37 passed in 38 s on 4 workers (`--dist load`), the eight VER-102 (p) tests among them.
- `test_gui_screens.py`, 153 passed in 152 s on 4 workers after item 3's move.
- `test_gui_plugins.py`, 9 passed; item 3's other files, 50 passed in 15 s.
- The `new-study` board of `frame.states.json`, rendered at 1440 and 2560, light and dark: no page error, no
  contrast, non-text or target finding.

**Decided**

- `suites/study.py` holds `NAME`, `TOPIC` (`study:study`), `RUN_TOPIC` (`study:run`), `SCENE_TOPICS` and a
  `StudySide` with `tools` and an empty `pane` alone; `web/plugins/study/index.ts` registers the four tools with
  `served: {read: study/pane, write: study/set}` and no views. Item 5 fills both.
- `runs.RUNS_TOOL = "study:runs"`; `frame.NEW_STUDY_TOOL = "study:overview"`; `FrameSide.new_study` answers
  `{select, tool}` and *New study*'s dialog runs `app:show-tool` on it.
- `commands.ts`: `showTool`, `takeEntry` and `onShownAgain`; a tool shown again for its item sends `shown` with
  the entry at once. `Asking.cancel` tells `app:ask` a cancel; the dialogs' `close` calls it.
- The study plugin's tools stand first under a study, so `test_gui_frame.py:_served` now shows the fixture's
  tool by `app:show-tool`; the fixture's file tool gained an action `show`. The test hook's `state()` gained
  `tool` and `dialog`.
- `gui/web/study.py` holds the shared logic under public names (`text_of`, `sets`, `default_of`, `offered`,
  `parsed`, `sweep_rows`, `axis_names`, `written_axes`, `models`, `listed`, `axes`, `axis_paths`,
  `physics_rows`, `value_label`, `value_mark`, `value_hint`, `graph` with `GraphBox`/`Graph`,
  `pair_charge_map`, `planned`/`forget`/`Planned`, `point_states`, `point_rows`, `study_entries`, `picked_run`,
  `Listed`/`listed_runs`, `entry_record`, `replayed`, `record_quantities`); `study_tools.py` imports them under
  its old private names. `UNITS` moved from `tools.py` to `fields.py`. A graph box's `question` is set only
  where the pairing differs; a model box opens the kind's first tool of `screens.SUITES`.
- The K3 walks of `physics`, `continuum` and `molecular.states.json` confirm *Stop exposing*'s question.

**Open**

None for the author.

Not verified: that the three K3 walks above still pass (run them in item 7); `app:show-tool`'s `entry` through
a real run's queue line (VER-108's test, item 6).

**Next**

The next helper reads `.claude/skills/np-implement/wp.md` and `docs/plans/phase-8/wp8.10-study-and-the-runs.md`,
then starts item 5: Study's side in `src/nanopnp/gui/workbench/suites/study.py` (its reads and writes per the
plan's *The side*, over `gui/web/study.py`) and `web/plugins/study/index.ts` with the `study:graph` view kind;
then `uv run just web` and `uv run pytest tests/tier1/test_gui_study_side.py tests/tier1/test_gui_plugins.py`
(browser: `NANOPNP_CHROMIUM=/usr/bin/google-chrome NANOPNP_REQUIRE_BROWSER=1`). Screens: render with
`NODE_PATH=/opt/node22/lib/node_modules`.
