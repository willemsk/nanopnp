# WP8.13 hand-off, implement after item 9

- **Step:** Implement. Items 1 to 9 are built and ticked; item 10 is next, its executor `general-purpose` on Sonnet
  at high effort, handed back as `WORKER`. No package PR is open yet: `finish.md` opens it at the package's end.
- **Done:** `f2fe49b` today's workbench removed, the rebuilt one alone (item 9); `4a5db03` its tick; this note.
- **Measured:** Item 9: Tier 1 less `ci`, 2,246 passed in 194 s (`-n 4 --dist load`, one BLAS thread), its one
  failure, CON-09's `uplot` case, fixed before the commit; the three `test_gui_states_*.py` and `test_gui_frame.py`,
  105 passed in 120 s; `test_gui_server.py` and `test_gui_analysis.py`, 24 passed in 46 s (`NANOPNP_REQUIRE_BROWSER=1`);
  the static checks, 38 passed in 33 s. `test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record`
  fails without `OMP_NUM_THREADS=1` (route agreement's relative difference reproduced 2.2 × 10⁻⁵ apart, tolerance
  10⁻⁶) and passes with it, as the gate sets it; not checked on `main`.
- **Decided:**
  - Item 9 also amended CON-09 (its `webgui` sentence; the LGPL and MPL rule kept for any front-end file) and
    rewrote §5.3.5's settings NOTE's layout and `keys` sentences. ADR-004's packaging NOTE lost its shipped-renderer
    clause; *Renderers* gained "Mol* and KaTeX SHALL ship as their unmodified releases, served as separate files
    beside their licence texts (CON-09)". VER-44 is now "Live convergence monitoring", its field viewer gone.
  - `render_shell.py` was deleted in item 9 (it no longer imported); item 11 still owes `np-gui/render.md`.
  - `io/project.py:RETIRED_KEYS = ("layout",)` is what `read_project` and `History._keys` drop.
  - `screens.Suite` keeps `id`, `title`, `tools`; `Tool` drops `view`. `states.legacy_comparison(project, name,
    first, second, **values)` returns the file's path.
  - `knowledge/07-software-stack/05-gui-and-packaging.md` lost its two `webgui` scene sections; its shortcut claim
    names `test_gui_frame.py::test_ver102_f_…`. `01-fem-backend-ngsolvenetgen.md` lost its rendering row. Item 14
    still owes the rest of both notes (NiceGUI, Quasar, `webgui` sections) and a log line.
  - `changelog.d/wp8.13.md` exists with the opening paragraph and two **Removed** bullets; item 14 adds the rest.
  - The views' `NOTICE.md` files (still under `gui/web/assets/`) now cite *Renderers*; the CON-09 test runs over
    `molstar` and `katex` alone.
- **Open:** None.
- **Next:** This helper handed back `WORKER` for item 10 (`general-purpose`, Sonnet 5.5 at high effort). The main
  session lands these commits, then starts the worker. A fresh helper, given the worker's reply, reruns
  `uv run pytest tests/tier1/test_gui_server.py tests/tier1/test_gui_selftest.py` and, after `uv run just web`, with
  `NANOPNP_REQUIRE_BROWSER=1`, `tests/tier1/test_gui_plugins.py`; on a pass it ticks item 10 in its own commit and
  hands back `WORKER` for item 11 (same agent and model; *Implementation details* item 11, D4's grounding of
  `kit.cjs`, `frames.cjs`, `redraw.cjs`, `shoot.cjs`, `colab.sh`, and `np-gui/render.md`, whose `render_shell.py`
  is already gone). On a failure it reverts the worker's commit and retries once with a new worker
  (`sub-agent.md`).
