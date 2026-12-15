# WP8.12 hand-off, item 8, parts 3 and 4

- **Step:** Implement, item 8 (the side as ruled), parts 1 to 4 committed; item 8 stays unticked.
  Opus 5.5 at high.
- **Done:**
  - `3897cbc` feat: Analysis's Probes, Quantities and Cut values as bottom-panel tabs (WP8.12 item 8, part 3)
  - `613bb65` feat: Result on a queue line and Show result in Study's Runs show the run in Analysis (WP8.12 item 8,
    part 4)
  - this note's commit
- **Measured:** `test_gui_frame.py`, `test_gui_analysis_side.py` and the static checks 148 passed (89 s, `-n 4
  --dist load`); `test_gui_study.py`, `test_gui_study_side.py`, `test_gui_frame_side.py` and `test_gui_plugins.py` 43
  passed (61 s); `test_project.py`, `test_analysis.py` and `test_project_results.py` passed. Browser tests ran under
  `NANOPNP_REQUIRE_BROWSER=1` with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`;
  set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` for `test_project.py`.
- **Decided:**
  - *Probes* lists each probe's r, z, potential and each ion's concentration over the shown run;
    *Cut values* lists, under each cut, those fields' lowest and highest value along it and where
    (`gui/web/analysis.py:probe_quantities`, `cut_extremes`). The read `values` is now `quantities`.
  - The frame mounts a suite's table outside the dock through `workspace.embed(element, place, kind, subject,
    refuse)`, its id `bottom:<view id>`; `workspace.refused` routes an embedded view's refusal to it.
    `BottomPanel.tsx:SUITE_TABS` holds Analysis's three; the saved tab stands while another suite shows the queue.
  - A probe's row edits no r or z: REV-8.12-2, open, for the review.
  - A served form's `Action` takes `command` and `args`, which the host runs in place of the write
    (`served.ts`; `docs/guide/plugins.md`). `_result_of` gives a study's run alone a result, not a build.
  - `analysis:show-run` (`web/plugins/analysis/index.ts:showRun`) shows the suite, reads `tree`, writes `show`
    with `root` from `frame/project`, then runs `app:show-item` on the answer's `select`.
- **Open:** None.
- **Next:** Continue item 8 with what is left of its list, in this order, each a part committed with its tests:
  1. The reads `point`, `pair` (mirrored; side by side as two linked `views:map`), `difference` and `revolved`'s
     numbers, replacing `map`'s refusal of a comparison; `scrub`, the sweep group's point held per project folder.
  2. The strip's chooser (WB-114) and the scrubber and two-run choice in strip and form (WB-117): a scene field the
     views' strips draw as a chooser, writing the group's `data` (one step) or the scrub point (no step).
  First action: read `AnalysisSide.map` in `src/nanopnp/gui/workbench/suites/analysis.py` (its refusal of a
  comparison) and `mirrored_map`, `pair_maps` and `difference_map` in `src/nanopnp/gui/web/analysis.py`.
  Item 8 is done when `uv run pytest tests/tier1/test_gui_analysis_side.py tests/tier1/test_gui_study_side.py
  tests/tier1/test_gui_frame.py tests/tier1/test_project.py tests/tier1/test_project_results.py` pass, after
  `uv run just web`.
