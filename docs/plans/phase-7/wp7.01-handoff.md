# WP7.01 hand-off

**Step.** Implement, at the compaction checkpoint: items 1 to 4 are ticked; item 5, the fold's `--update`, is next.

**Done.**

- `a55dd11` feat: Python 3.12 the minimum (WP7.01 item 1)
- `330650c` ci: the pipeline reviewed for Python 3.12 (WP7.01 item 2)
- `f11778e` build: Pint 0.26.2, its 3.11 bound released (WP7.01 item 3)
- `317c4f5` build: the tools and the docs group at their newest (WP7.01 item 3)
- `08de771` build: the runtime that computes no number at its newest (WP7.01 item 3)
- `9e5cb44` docs: tick WP7.01 items 3 and 4 (WP7.01 item 4)
- This commit, `docs: WP7.01 hand-off, implement`.

**Measured.**

- The commit hook (lint, types, Tier 1 without the browser): 152 to 161 s a commit.
- `uv run just docs`: 10 to 11 s of build, passing on each of item 3's trees.
- `tests/tier1/test_gui_screens.py` with the browser was not run whole here: 2 of 149 passed in 15 s on
  Playwright 1.65.2 and Chromium 1243; the whole file at `-n 8` passed 230 s unfinished. The land's push gate runs it.
- `uv.lock` after item 3: 149 packages; NumPy 2.5.2, SciPy 1.18.0, MDAnalysis 2.10.0, Shapely 2.1.2, NGSolve and
  Netgen 6.2.2606 held for items 6 and 7.

**Decided.**

- Item 1: the three methods of `io/models.py` that used the module's `D` (`attached`, two `carried`) take PEP 695's
  form too, so no module `TypeVar` is left; ruff's UP049 renamed the private parameters (`_T` → `T`).
- Item 2: `cache-apt-pkgs-action@v2` keeps v1's inputs, but its maintainer calls it early: the nine release
  legs of item 10 are its first trial; a failure there moves it back to `@v1.6.3` as D6 holds a library.
- Item 3: NiceGUI 4's pool calls raise `CancelledError` instead of returning `None` (D4's adaptation, recorded in
  knowledge note 5). `changelog.d/wp7.01.md` holds the **Removed** and two **Changed** bullets; item 9 adds the
  table of updates.
- The plan's Status line reads "in build"; the stream's `current.md` waits for the finish.

**Open.** None.

**Next.** Land these commits with `land: lease 9f1b885d1168b9d167e617ebbc1562340bccee99` (the branch restarted from
`origin/main`). Then the next helper reads `.claude/workflow/helper.md` and `.claude/skills/np-implement/SKILL.md`,
and starts item 5 of `docs/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md`: read
`src/nanopnp/validation/stability.py` (`fold`, `compare`) and `tests/tier1/test_stability_golden.py`, add
`pin_drift` and `fold(..., update=True)` per *Implementation details*, item 5, then
`uv run pytest -q tests/tier1/test_stability_golden.py`.
