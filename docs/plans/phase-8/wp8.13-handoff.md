# WP8.13 hand-off, implement to the second checkpoint

- **Step:** Implement. Items 1 to 7 are built and ticked, and the second compaction checkpoint (item 8) is ticked; the
  next item is 9. No package PR is open yet: `finish.md` opens it at the package's end.
- **Done:** `255183f` the self-test serves the built workbench, the server tests on their own (item 6), `25841c3` its
  tick; `020df71` every tool row of every state draws (item 7), `1b770a1` its tick; this note with the checkpoint's
  tick.
- **Measured:** Item 6: `test_gui_frame.py`, `test_gui_workbench.py`, `test_gui_plugins.py`, `test_gui_server.py`,
  `test_gui_selftest.py`, `test_cli.py`, `test_gui_detach.py`, `test_error_base.py`, `test_layering.py` and
  `test_public_api.py`: 173 passed in 121 s (`-n 4 --dist load`, `NANOPNP_REQUIRE_BROWSER=1`). Item 7: the three
  `test_gui_states_*.py`, 24 tests, passed in 45 s (`-n 4 --dist load`); the slowest, `charged-tube`'s Molecular, 13 s.
  `uncharged` walks 6, 3, 3, 5 and 4 tool rows in Molecular, Meso, Continuum, Physics and Study.
- **Decided:**
  - `selftest.PAYLOADS` names `workbench` for `ngsolve.webgui`; `WORKBENCH_FILES` lists `plugins/views/index.js` and
    `plugins/views/molstar/molstar.js`. A child that prints no ready line still fails naming `nanopnp.gui.web.server`.
    `test_gui_selftest.py:MODULES` is `PAYLOADS` without `workbench`, the payloads its import checks walk.
  - `require_front_end` moved into `tests/tier1/gui_server.py`; `test_gui_workbench.py` no longer defines it.
  - `test_con09_the_vendored_libraries_are_unmodified` moved now into `test_gui_server.py`, still over
    `gui/web/assets/{molstar,katex,uplot}`; item 10 points it at `web/vendor/` and drops `uplot`.
  - Item 6 also amended ADR-004's packaging NOTE (the self-test's sentence), §7.6's CI paragraph
    (`06-continuous-integration.md`: each Tier 1 leg builds first) and VER-44 (its self-test clause dropped), and
    followed in `THIRD-PARTY-LICENSES.md`, the guide's self-test line, `--selftest`'s help and `frames.cjs`'s comment.
  - The walk, `tests/tier1/gui_states.py`, waits after each form until the open views stay the same for 500 ms, each
    drawn; a project state's suite must list a tool row.
  - For item 9: deleting `test_gui_screens.py` leaves three records naming it, to be repointed in that commit:
    `knowledge/07-software-stack/05-gui-and-packaging.md`'s `[tested: …test_ver78_a_rebound_shortcut…]` (VER-102
    (f)'s test holds the claim), `knowledge/07-software-stack/where-the-per-push-suites-time-goes.md`, and
    `.claude/skills/np-implement/wp.md`'s timing sentence. Until item 9, `test_gui_screens.py` still runs `--classic`
    under VER-78's old letters.
  - Browser tests here: `NANOPNP_CHROMIUM=$(ls -d /opt/pw-browsers/chromium_headless_shell-1243/*/chrome-headless-shell)`.
- **Open:** None.
- **Next:** The main session lands these commits with `just land <log>`. A fresh helper resumes at item 9: read the
  plan's *Implementation details* for item 9 and its D4 and D5 grounding, run `uv run just web`, then start by deleting
  `gui/web/`'s eleven NiceGUI modules with `shell.py`, `commands.py` and `assets.py`, and follow the imports
  `uv run mypy src/` reports.
