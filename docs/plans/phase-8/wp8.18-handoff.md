# WP8.18 hand-off, part 1 closed

- **Step:** Implement. Part 1 of the stack (items 1 to 5) is built. Its pull request's files are written, and the main
  session lands and opens it. Item 6, the first of part 2, is next.
- **Done:** `test: composed models against exact results, and the terms reference (WP8.18 item 4)`, and this note's
  commit, which ticks item 5.
- **Measured:** VER-128's numbers are in item 4's *Outcome* note and in the pull request. Tests, one thread for each
  linear-algebra library: 110 passed over `test_composed_models.py`, `test_installed_package.py`, the `architecture` and
  `cli` folders, `test_error_base.py` and `test_public_api.py`; 13 passed in the browser over
  `tests/gui/frame/test_gui_plugins.py`, whose plugin the fixture distribution installs. The strict documentation build
  passed on item 4's tree.
- **Decided:** Four of VER-128's five test functions carry the marker `ci` in their file, because the solves they share
  cost 11 s, so the push gate leaves them out and CI runs them. The rest is in the plan's *Outcome* note.
- **Open:** None.
- **Next:** Item 6 of `docs/plans/phase-8/wp8.18-the-composers-tool.md`, on part 2's branch,
  `claude/determined-albattani-biprm1-part2`, branched from part 1's landed head. Read *Item 6, the scene* under its
  *Implementation details* and VER-129 (`uv run .claude/scripts/clause.py VER-129`), then
  `.claude/skills/np-implement/screens.md`, and start in `src/nanopnp/physics/terms.py:Written`. Five facts help:
  - Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` in every call that runs tests. Without them two
    tests of `tests/tier1/physics/test_model_interface.py` fail at rounding, which is no fault of the code.
  - `physics/registry.py` holds what the chips draw from: `controls(name)`, `with_term(of, terms, name, kept=...)` for a
    chip's write, and `composes(name)`. `gui/web/physics.py` holds `kept_out` and `term_state`.
  - `pipeline/checks.py` has 1,263 lines against a bound of 1,266 (`test_layering.py`), so add nothing there.
  - To record one folder of answers in seconds, run `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -q
    tests/tier1/gui/test_gui_answers.py --record-answers <folder> -k <folder>`; it needs `uv run just web` once.
  - Playwright's own browser is absent on this machine. Before a browser test, set
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
