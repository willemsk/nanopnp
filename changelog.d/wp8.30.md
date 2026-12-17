WP8.30: the GUI tests made fast and steady (CON-13; VER-78; VER-79; VER-101 to VER-108; §7.1; §7.6;
RUL-P8.5-1 to RUL-P8.5-4; RUL-8.30-1 to RUL-8.30-9). The
[plan](../docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md) records the work and its measures.

- **Fixed**: on macOS, a workbench server that a Python process started in the background, and that has ended
  without that process reaping it, is seen to end at once, where a stop used to wait its full 30 s: without `/proc`,
  `nanopnp.gui.web.background.process_alive` reads the process's state from `ps`, and a zombie has ended.
- **Changed**: for contributors, the browser tests are a suite of their own, `tests/gui/` (`frame/`, `states/`,
  `suites/`, `views/`), marked `gui` by their folder. `uv run pytest` and a pull request's two browser legs, `tests
  (gui-suites)` and `tests (gui-frame)`, run it; the push gate runs none of it, and `ci` now marks only Tier 2's
  heaviest tests. Each worker keeps one Chromium and one workbench server per state, and each test resets the state
  it reads. A failing browser test in CI leaves its Playwright trace and screenshot as an artefact, kept 7 days.
- **Changed**: for contributors, the tests of Tiers 1 and 2 sit in folders named after the library's subpackages
  (`tests/tier1/mesh/`, `tests/tier2/physics/`, …), with `architecture/` for the guards and `examples/` for the
  worked examples. Every folder under `tests/` is a package: import a test module or helper as `from
  tests.gui.gui_server import until`, and reach the repository through `tests.REPOSITORY`. No two test modules may
  share a name.
- **Changed**: for contributors, a browser, server or process test waits on a condition, never on the clock. Ruff
  refuses `time.sleep` in `tests/gui/` and `tests/tier1/gui/`, and a guard test refuses `wait_for_timeout` and
  `networkidle` there. `pytest-playwright` joins the `dev` group, and CI caches Playwright's browser download.
- **Changed**: for contributors, the knowledge base's `[tested: …]` tags and the specification's test paths must
  name tests that exist, which the `records` tests check.
