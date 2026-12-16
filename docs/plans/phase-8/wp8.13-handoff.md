# WP8.13 hand-off, implement after item 10

- **Step:** Implement. Items 1 to 10 are built and ticked; item 11 is next, its executor `general-purpose` on Sonnet
  at high effort, handed back as `WORKER`. No package PR is open yet: `finish.md` opens it at the package's end.
- **Done:** `01273c5` Mol* and KaTeX vendored once under `web/vendor`, the `gui` extra without NiceGUI (item 10, by
  its worker); `c9ca499` its tick; this note.
- **Measured:** Item 10, checked again by this helper after `uv run just web`: `test_gui_server.py` and
  `test_gui_selftest.py`, 19 passed in 14 s; `test_gui_plugins.py` with `NANOPNP_REQUIRE_BROWSER=1`, 9 passed in 5 s
  (`-n 4 --dist load`, one BLAS thread). The worker's own runs: 57 passed over the server, self-test and three static
  checks; `test_gui_plugins.py` and `test_gui_frame.py`, 90 passed.
- **Decided:**
  - On this host Playwright's pinned headless shell (`chromium_headless_shell-1255`) is absent, so browser tests need
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`; without it every browser test errors.
  - `tests/tier1/test_gui_viewmodels.py`'s `nicegui` stays: it is a module that test asserts is not imported.
  - Item 10 amended no clause: §2.6's `gui` row already reads "FastAPI 0.165+, Uvicorn 0.55+".
  - Item 11 leaves `docs/design/workbench.md`'s `redraw.cjs` paragraph to item 14; plans of earlier packages,
    `CHANGELOG.md`, `docs/design/reviews/`, `docs/design/spike/` and `docs/design/generators/` stay as records.
- **Open:** None.
- **Next:** This helper handed back `WORKER` for item 11 (`general-purpose`, Sonnet 5.5 at high effort). The main
  session lands these commits, then starts the worker. A fresh helper, given the worker's reply, reruns
  `node --check` on `.claude/scripts/gui/{kit,frames,shoot}.cjs`, `NODE_PATH="$(npm root -g)" node -e
  'require("./.claude/scripts/gui/frames.cjs")'` from the repository root (`kit.cjs` has no `require.main` guard, so
  `git grep -e redraw.cjs -e render_shell .claude CONTRIBUTING.md` must find nothing instead), and `NODE_PATH="$(npm root -g)" node
  .claude/scripts/gui/shoot.cjs --self-check <scratch>/selfcheck`, then reads the worker's diff of
  `np-gui/render.md` and `CONTRIBUTING.md` for the review half of the done-criterion. On a pass it ticks item 11 in its
  own commit and runs item 12, the compaction checkpoint (`np-implement/finish.md`); on a failure it reverts the
  worker's commit and retries once with a new worker (`sub-agent.md`).
