# WP8.12 hand-off, item 8, parts 1 and 2

- **Step:** Implement, item 8 (the side as ruled), parts 1 and 2 of it committed; item 8 stays unticked.
  Opus 5.5 at high.
- **Done:**
  - `32733f4` feat: Data grouped by study, the shown run following the project's newest, tiles by command (WP8.12
    item 8, part 1)
  - `8ba14e4` feat: a run's deviations as one line with Show the N, and Solve again (WP8.12 item 8, part 2)
  - this note's commit
- **Measured:** `test_gui_analysis_side.py` 32 passed (12 s, `-n 4`); `test_project_results.py` 21 passed;
  `test_gui_frame.py` and `test_gui_plugins.py` 84 passed under `NANOPNP_REQUIRE_BROWSER=1`; `test_project.py` 14
  passed; the static checks 38 passed. Two traps of this host: Playwright's browser is absent, so set
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`;
  and `test_project.py`'s rebuild test misses its 10⁻⁶ on `route_agreement.relative_difference` unless
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` are set, as `CLAUDE.md`'s parallel row says.
- **Decided:**
  - *Lay out as tiles* is generic: `Tree.layouts`, `{id, label, layOut}` in `workbench-api.d.ts` (and the example's
    copy), each registered by the host in `frame/commands.ts:syncLayoutCommands` as `<plugin>:lay-out-<id>`, asking
    first as *Reset the layout* does, enabled only while its suite is shown, and listed after *Reset the layout* in
    the View menu (`TitleBar.tsx`). `docs/guide/plugins.md` lists it. Analysis registers no `layOut`, so it opens in B.
  - `show(follow=True)` with no study writes `RunNode(id="shown")`; a pinned shown run still names its study.
  - The deviations' *Show the N* toggle is held in `AnalysisSide.unfolded` (no file, no step); the note's action
    `deviations` and *Solve again*'s `again` go through `_act_run`.
  - `.claude/scripts/gui/analysis.states.json` still uses the removed queries `layout` and `grouping`; item 12
    rewrites it (tiles by `"execute": "analysis:lay-out-tiles"` with `{asked: true}`).
- **Open:** None.
- **Next:** Continue item 8 with what is left of its list, in this order, each a part committed with its tests:
  1. `BottomTab` in `src/nanopnp/io/project.py` admits `probes`, `quantities`, `cut-values`; `web/src/frame/BottomPanel.tsx`
     lists them after `TABS` while Analysis is shown, each a `views:table` of `source: analysis/<read>`; a saved one
     not listed shows `queue`. The side gains the reads `probes`, `quantities` (rename or alias `values`) and `cuts`.
  2. `frame.py:_result_of`'s folder becomes the queue line's *Result* button; Study's *Runs* gains *Show result*;
     both run the command `analysis:show-run`, registered in `web/plugins/analysis/index.ts`, which shows Analysis,
     reads its tree, then writes `show` with the run's folder.
  3. The reads `point`, `pair` (mirrored; side by side as two linked `views:map`), `difference` and `revolved`'s
     numbers, replacing `map`'s refusal of a comparison; `scrub`, the sweep group's point held per project folder.
  4. The strip's chooser (WB-114) and the scrubber and two-run choice in strip and form (WB-117): a scene field the
     views' strips draw as a chooser, writing the group's `data` (one step) or the scrub point (no step).
  First action: read `BottomTab` in `src/nanopnp/io/project.py` and `TABS` in `web/src/frame/BottomPanel.tsx`.
  Item 8 is done when `uv run pytest tests/tier1/test_gui_analysis_side.py tests/tier1/test_gui_study_side.py
  tests/tier1/test_gui_frame.py tests/tier1/test_project.py tests/tier1/test_project_results.py` pass, after
  `uv run just web`.
