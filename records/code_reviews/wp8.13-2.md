# Code review wp8.13-2: today's workbench leaves, the package's review

2026-12-16 · PR #886, head `11dbb633` on base `6844f1cd` · scope: `git diff 6844f1cd...11dbb633` (190 files) against
the plan [`docs/plans/phase-8/wp8.13-todays-workbench-leaves.md`](../plans/phase-8/wp8.13-todays-workbench-leaves.md),
VER-78 (restated), VER-102 (w) to (y), VER-43, RSK-13, VER-44, VER-109 (b), VER-111 (a), VER-88, FR-32, FR-34,
CON-09, QR-16, ADR-004, RUL-8.13-1 and RUL-8.13-2 · reviewer: `np-reviewer`, Opus 5.5, with the `/code-review` hunt
on `11dbb633` as leads · status: completed.

Checks run: `uv run just web`, then `uv run pytest tests/tier1/test_gui_frame.py tests/tier1/test_gui_frame_side.py
-k "ver102_y or ver102_x or settings or store"` (14 passed, the browser's with `NANOPNP_CHROMIUM` naming the local
headless shell), `tests/tier1/test_gui_selftest.py tests/tier1/test_gui_server.py tests/tier1/test_project.py
tests/tier1/test_gui_history.py -k "ver43 or con09 or ver78 or fr32_a_v06 or layout or rsk13 or ver60"` (18 passed,
the whole self-test among them) and `-m records` (3 passed). A scratch browser test, outside the tree and not
committed, answered `store-clean` with a refusal: it failed on `11dbb633` (no refusal shown after the question) and
passed after the fix. No benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 is the hunt's lead; 2 to 4 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/src/frame/Settings.tsx:290` | Axis 2 (RUL-8.13-2; plan item 4: a `StoreError` or `OSError` raised as `InvalidValueError` with its words). The question replaces Settings, which unmounts `StoreBlock`; `run` reopens Settings with a new block, and the write's rejection called the dead block's `setRefusal`, so a refused clean-up (`StoreBusy` while a solve holds the store) was said nowhere. `Confirm` swallows `run`'s promise. Confirmed by the scratch test | Fixed in `9c9e64f1`: the refusal is kept outside the block and heard by the block mounted after the answer; a new question clears it, and Settings opened afresh starts clear |
| 2 | Nit | `specification/07-verification/02-tier-1.md:82` | Axis 2 (VER-102 (y); "update the specification in the same commit"). Round 4 reworded the store's line to "<total> in <entries> results, <kept> of it in use." (`0230edc4`) and the test asserts "0 B in 0 results", but VER-102 (y) still quoted "The store holds 0 B in 0 results". Confirmed | Fixed in `9c9e64f1`: the clause quotes "0 B in 0 results" |
| 3 | Nit | `pyproject.toml:190` | Axis 1 (D4; item 10). The per-file `SIM117` ignore on `src/nanopnp/gui/web/*`, justified by NiceGUI's nested `with` layouts, outlived them: ruff passes on `gui/web/` without it. Confirmed | Fixed in `9c9e64f1`: the ignore and its comment go |
| 4 | Nit | `.claude/scripts/gui/shoot.cjs:561` | Axis 1 (D4; item 11). The lost-server guard looked for NiceGUI's "Connection lost." notice, which no page now shows, so a shot of a frame that lost its server passed as a good one. Confirmed | Fixed in `9c9e64f1`: it looks for the frame's notice, "The connection to the workbench's server is lost." (`store.ts:LOST`) |

The fix commit is `9c9e64f1`; this report is its own commit. Nothing is left open.

## Checked and found true

- **The removal (D4).** No module under `src/`, `tests/`, `web/`, `.github/` or the GUI scripts imports or names
  NiceGUI, `ngsolve.webgui`, `settings_page`, `test_gui_screens`, `render_shell.py`, `redraw.cjs`, `post/scenes.py` or
  `gui/web/assets/` (the knowledge's dated NiceGUI facts and the backend guard's synthetic `ngsolve.webgui` stay, as
  records). `render.py` keeps the charge's request and process alone; `--classic` is gone from the parser, the
  refusals and the detach path; `_gui` asks for `fastapi` and `uvicorn` only; `BUILTIN_RAISES` loses the HTTP row and
  renames `size_text`'s, and VER-88's test reads both.
- **The vendored files (CON-09; item 10).** Mol* and KaTeX move byte for byte to `web/vendor/`; `plugin.json`,
  `build.mjs`, `.gitattributes` and `biome.json` follow, and `test_con09_the_vendored_libraries_are_unmodified` reads
  them against their `NOTICE.md` digests.
- **The themes (D2; RUL-8.13-1; VER-102 (x)).** `chosen_theme` reads None for `system` and for a theme `load` lacks;
  a user's view merges its base's colours under its own; `css` is built only from token names and `#rrggbb` values;
  `theme_colour` refuses a shipped or missing name and `save` refuses before writing, so a refused colour leaves the
  file unchanged. `setTheme` sets `data-theme` to the base, adds or removes the `np-user-theme` rule, and emits `theme`
  when the base or the rule changes; the media listener moves only a page with no `data-theme`. `TOKENS` resolves
  beside the module in a wheel (the force-include retargeted) and to `docs/design/tokens.css` in a checkout.
  `test_ver102_x_a_colour_set_stands_in_the_theme_file_and_its_rule` is not in (x)'s list of `FrameSide` cases, but it
  is the browser case's oracle one level down and the only cover of the colour's write on the push gate; kept.
- **The store (D3; RUL-8.13-2; VER-102 (y)).** `store` is `ProjectStorage.usage` over `bench.held`, None with no
  project; `store-clean` joins `UNRECORDED` and the page's `PROJECT_WRITES`, so it names the laid-out project; both
  buttons ask whatever `confirm` says (`always`), and the line re-reads on `frame:store`, which the project's topics
  also name.
- **The project file (D5; FR-32; VER-111 (a)).** `RETIRED_KEYS` is dropped by `read_project` and by `History._keys`
  before `model_validate`, and `WINDOW_KEYS` loses `layout`; `test_gui_history.py` undoes a rename in a file holding
  `layout: {}` and `test_project.py`'s v0.6 file reads and writes again without it. `legacy_comparison` writes runs
  relative to the root and indexes the name, as VER-109 (b) now says.
- **The self-test (D6; VER-43; RSK-13).** An unbuilt front end fails as the payload `workbench` with
  `require_built`'s words; the child serves the installed files and each is compared by its bytes with `static`, so
  the copy whose `index.js` differs fails naming it. The `tier12` action and the `nightly` job set up Node 22 and run
  `uv run just web` before their tests and the self-test, at the `setup-node` pin the `tests` job uses.
- **VER-78 (D7).** The three state files walk each tool row of each suite in `empty`, `charged-tube`, `uncharged` and
  `refused`, one test per state and suite, each assertion the list of failed rows, the page's errors and the requests
  off the origin; the server's tests moved to `test_gui_server.py` with their helpers in `gui_server.py`.
- **`shoot.cjs --self-check`.** The triangle's centroid, (0, −4/15) in clip space, falls in pixel row 93 of 256 (row
  centre −0.270), inside the triangle, so the read pixel tests the draw.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or tolerance;
  `test_library_behaviour.py` loses only its `webgui` half, its Newton and assembly assertions unchanged.
- **Test scope (§8.2.13 N1).** Every added test asserts a case of VER-78, VER-102 (w) to (y), VER-43, VER-111 (a) or
  FR-32; `test_scenes.py` leaves with the field viewer, and `test_gui_settings.py` loses only the palette assertion
  of the removed commands. No test was dropped by this review.
