# WP8.12 hand-off, implement items 1 and 2

- **Step:** Implement. Items 1 and 2 are built, tested and ticked; item 3, the first cut of Analysis, is next. The
  stretch stops before item 3 because item 3 is the package's largest item and needs a fresh context.
  Opus 5.5 at high.
- **Done:**
  - `b08dc4a` feat: the results file's plot groups, defaults and the library's reads (WP8.12 item 1).
  - `07b8eef` docs: tick WP8.12 item 1.
  - `6dc4841` feat: a suite's served tree in the frame, and a plot's picks (WP8.12 item 2).
  - `8a30645` docs: tick WP8.12 item 2.
- **Measured:** `test_project_results.py` and `test_analysis.py`: 31 tests pass, (c)'s arrows at 10⁻¹² relative.
  `test_gui_frame.py`, `test_gui_scenes.py` and `test_gui_plugins.py` pass: 95 tests in 84 s on 4 workers with
  `--dist load` and a browser. The three static checks (VER-88, VER-61, VER-45) pass.
- **Decided:**
  - `AnalysisModel.fields(run, write=True)` writes through `ProjectResults.fields`, and without `write` it returns
    None as before, so today's screen is unchanged (D1). The plan holds this as an Outcome annotation.
  - REV-8.09-1 is `fixed` for the new side. REV-8.12-1 is new and `open`: a moved project's run cannot restore its
    fields where its inputs were copied in, because the run's `case.yaml` names them by absolute path. It is
    for the author at the review. The moved-project test links its mesh (`import_case(..., link=True)`).
  - A sweep varies the bias where its points' assigned `boundary_conditions.bias_V` or recorded `bias_V` differ.
  - VER-102 (v), new: the served tree's frame tests use the fixture plugin `panes`, which registers a tree and the
    tool `panes:node` for Analysis.
  - A node's id is `<plugin>/<branch>:<id>`, and `platform/trees.ts:isNode` tells it from an item by its `:`.
    A head's + sends `node: "<plugin>/<branch>"`. Node icons are `icons.tsx:TREE_ICONS`.
  - `scenes.plot(picks=, pick=, context=)`; the plot view sends `{...context, key}` on a click or on Enter.
- **Open:** None.
- **Next:** Start item 3 of `docs/plans/phase-8/wp8.12-the-tree-of-results.md`: write
  `src/nanopnp/gui/workbench/suites/analysis.py:AnalysisSide` after `suites/study.py:StudySide`, its `SIDES` row in
  `suites/__init__.py`, and `web/plugins/analysis/` (`index.ts`, `plugin.json`) after `web/plugins/study/`. The
  plugin calls `workbench.trees.register({suite: "analysis", read: "analysis/tree", write: "analysis/act",
  topics: ["analysis:results", "frame:queue"]})`. These facts bear on the side:
  - The map view sends `probe` `{...context, r_nm, z_nm}` with no id, so a placed probe takes a new id.
    `scenes.ProbeMark` holds no id, so a probe moves through its form. A cut sends `{...context, id?, axis,
    at_nm}`.
  - `ProjectResults.defaults()`, `fields`, `scale_of`, `api.results.differences` and `plot.data.field_arrows` and
    `revolved` are ready, as is `SHOWN = "shown"` in `api/project/results.py`.
  - The side's writes change `results.yaml` and so are steps with no code of their own (`history.py`).
  - Write `tests/tier1/test_gui_analysis_side.py` (VER-112 (b), (f) to (h)) over `states.boot("solved")`, as
    `test_gui_history.py:_undone_and_redone` checks a write. Run it and `test_gui_plugins.py`, then
    `uv run just web`.
  - Browser tests here need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
    Playwright's own browser is absent.
