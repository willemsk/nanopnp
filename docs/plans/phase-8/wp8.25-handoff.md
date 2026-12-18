# WP8.25 hand-off

**Step:** implement; items 1 to 3 built and ticked. Item 3, the first compaction checkpoint, is ticked; item 4 is
next.

**Done:**

- `2dd6c7e` docs: tick WP8.25 item 2.
- `38fa127` docs: tick WP8.25 item 3.

**Measured:**

- The `RUN` of the browser suite, `tests/gui/`, on `00acc4e`: 285 passed in 546 s, `exit 0`
  (`/home/user/nanopnp/.git/wp8.25-gui-item2.log`).
- The fast static checks (VER-88, VER-61, VER-45): 38 passed in 30 s.

**Decided:**

- The land's `ecd3502` fixed VER-89 (c): `follow.py`'s `_read` finds run records by
  `(root / RUNS_FOLDER).glob(f"*/*/{RUN_RECORD_FILENAME}")`.
- In this environment the pinned Playwright's headless shell is absent, so a browser `RUN` adds
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium` to its command (`tests/gui/conftest.py`'s
  `browser_type_launch_args`); a helper running a browser file itself adds it beside `NANOPNP_REQUIRE_BROWSER=1`.
- Item 2's settled names stand as the plan's *Implementation details* and its Outcome hold them:
  `ProjectResults.script` and `.notebook` in `api/project/scripts.py`; `exports.drawn_runs`; `Follow.settle` and
  `Follow.reading` taking `opened`; `Project.reads_back()`; `history.forget`.

**Open:** nothing is with the author.

**Next:** start item 4 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md` (the two actions and the
notebook's server: `AnalysisSide.python` and `.notebook` in `src/nanopnp/gui/workbench/suites/analysis.py`, the new
`src/nanopnp/gui/workbench/notebooks.py`, `_export_section`'s two actions, `web/plugins/analysis/index.ts`'s
`analysis:copy-python` and `analysis:open-notebook`, and `("analysis", "notebook")` in `frame.py:UNRECORDED`), as
its *Implementation details* say, with ADR-004's desktop-wrapper NOTE amended. Its done-criterion runs
`uv run pytest tests/tier1/gui/test_gui_notebooks.py` and, after `uv run just web`,
`NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/opt/pw-browsers/chromium uv run pytest -n auto --dist load
tests/gui/suites/test_gui_analysis.py`.
