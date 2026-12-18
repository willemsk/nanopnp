# WP8.25 hand-off

**Step:** implement; items 1 to 4 built and ticked. Item 5 is next.

**Done:**

- `b938efb` feat: Copy Python and Open in Marimo on Analysis's plots (WP8.25 item 4).
- `49cd9d4` docs: tick WP8.25 item 4.

**Measured:**

- `tests/tier1/gui/test_gui_notebooks.py`: 3 passed in 23 s; a notebook server answers `/health` within 2.2 s here.
- `tests/gui/suites/test_gui_analysis.py` under `NANOPNP_REQUIRE_BROWSER=1`, `-n 3 --dist load`: 22 passed in 75 s.
- The fast static checks (VER-88, VER-61, VER-45) with the notebooks file: 41 passed in 92 s.
- `test_gui_follow.py`, `test_gui_history.py`, `test_gui_workbench.py`, `test_written_architecture.py`: 87 passed;
  `-m records`: 6 passed; `uv run just docs`: exit 0.

**Decided:**

- `Opened.notebooks` is `gui/workbench/notebooks.py:Notebooks`; `server.py`'s `lifespan` calls
  `opened.notebooks.stop()` after `_stop_children()`. Item 5 adds the consoles' stop beside it.
- `notebooks.py` ends a server's process group (`os.killpg`, `SIGTERM`, a 5 s wait, then `SIGKILL` of the group) and
  `taskkill /T /F` on Windows, with the Popen branched by platform for mypy. Item 5's `Console.end()` may reuse that
  pattern.
- *Open in Marimo* is drawn `held` with `notebooks.MARIMO_MISSING` where Marimo does not import; the write still
  refuses first and writes nothing.
- The plan's Outcome under item 4 records the clipboard asked at the click and Playwright's `wait_for_function` not
  awaiting a promise; VER-103 (x)'s `_copied` in `tests/gui/views/test_gui_views_others.py` now polls with `until`
  (5 passed). The knowledge note `pytest-playwright-under-a-server-pool.md` and `knowledge/log.d/2026-12-18-wp8.25.md`
  hold it.
- The holds of RUL-8.25-1 and RUL-8.25-2 now name ADR-004's *Built in Phase 8*, no longer open.

**Open:** nothing is with the author.

**Next:** start item 5 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md` (the console's process and the
`console` extra: `src/nanopnp/gui/workbench/console_worker.py`, `console.py:Console`, `suites/console.py:ConsoleSide`,
`pyproject.toml`'s `console = ["ipython>=9.19.1"]` then `uv lock`, `selftest._exercise_console`, the consoles'
stop in `server.py`'s `lifespan`), as its *Implementation details* say, amending §2.6's NOTE, ADR-004's *Built in
Phase 8* and `knowledge/07-software-stack/06-licence-summary.md`. Its done-criterion runs `uv run pytest
tests/tier1/gui/test_gui_console.py tests/tier1/gui/test_gui_selftest.py`, then the land's push gate.
