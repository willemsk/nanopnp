# Code review wp8.13: today's workbench leaves, the plan's review

2026-12-16 · PR #884, head `d682144` · scope: the plan
[`docs/plans/phase-8/wp8.13-todays-workbench-leaves.md`](../plans/phase-8/wp8.13-todays-workbench-leaves.md) and
[the list](../plans/phase-8/wp8.13-what-todays-workbench-does.md), against `SPECIFICATION.md`, RUL-8.13-1, RUL-8.13-2,
RUL-8.11-1, RUL-P8.3-1, RUL-p827-4 and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at
medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.5 at high, the
author's choice · status: completed, every finding fixed, no ruling changed.

Checks run by the fixer: each finding read against the code at `d682144` (`gui/workbench/history.py`'s `_set`,
`_keys`, `_check` and `WINDOW_KEYS`; `io/project.py:read_project` and `write_project`; the imports of
`tests/tier1/test_gui_screens.py` by `gui_views.py`, `test_gui_frame.py`, `test_gui_plugins.py` and
`test_gui_workbench.py`, and `gui_physics.py`'s of `gui_views`; `.github/actions/tier12/action.yml` and `ci.yml`'s
`tests`, `platforms`, `full-matrix` and `nightly` jobs; `test_gui_selftest.py`'s tests; `web/biome.json`, the
`justfile`'s `web` recipe and `.gitattributes`; `.claude/scripts/gui/frames.cjs`, `kit.cjs`, `redraw.cjs`'s exports,
`colab.sh`'s pack and `shoot.cjs`'s `--self-check`; `web/src/platform/state.ts:setTheme` and its media listener,
`web/src/main.tsx:applySettings` and the views that listen on `theme`; `validation/errors.py:BUILTIN_RAISES`;
`frame/store.ts`'s topics and `ProjectStorage.usage`; `gui/web/theme.py:load` and `user_themes`); the plan's words
counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 9 are the review's findings, in its order. Each was confirmed against the code.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | D5; item 9 | `layout` was dropped only by `read_project`, but `History._set` validates the raw YAML from `_keys` itself and `WINDOW_KEYS` lists `layout`, so undoing the first edit of any project written today (which holds `layout: {}`) fails `extra="forbid"` | Fixed: item 9 has `History._keys` pop `layout` and `WINDOW_KEYS` lose it; D5 and its grounding name the history's path; a `test_gui_history.py` row (VER-111 (a)) undoes a rename in a file holding `layout: {}` |
| 2 | Important | Item 6; item 9; grounding D7 | Deleting `test_gui_screens.py` broke `gui_views.py`, `test_gui_frame.py`, `test_gui_plugins.py` and `test_gui_workbench.py`, which import `CLI`, `_launch`, `_start`, `_status`, `_stop` and `STOP_WITHIN_S` from it, and through `gui_views` every `gui_physics.served` test | Fixed: item 6 creates the helper module `tests/tier1/gui_server.py` holding `BROWSER_ARGS`, `_launch`, `CLI`, `MODULE`, `STOP_WITHIN_S`, `_start`, `_launched`, `_stop`, `_status` and `_outside_address`, the four importers repointed; `test_gui_server.py` holds the server's tests; grounding D7 names the importers |
| 3 | Important | D6; item 6 | The self-test refusing an unbuilt front end would fail the `tier12` action's legs (push to `main`, three platforms; the release matrix) and the `nightly` legs, which run it, and `test_ver43_the_whole_selftest_passes`, without `uv run just web` | Fixed: item 6 sets up Node 22 and runs `uv run just web` in the `tier12` action and the `nightly` job before their tests; `test_gui_selftest.py`'s built cases skip unbuilt unless `NANOPNP_REQUIRE_BROWSER=1`, as `test_gui_server.py` does; D6 and grounding D6 say so |
| 4 | Important | Item 10 | Mol* and KaTeX in `web/vendor/` fall under Biome's `**` and outside `.gitattributes`' `-text` lines | Fixed: `web/biome.json` excludes `vendor/`; `.gitattributes`' Mol* and KaTeX lines follow the move, its `uplot`, `webgui` and `third_party` lines going; grounding D4 states both files |
| 5 | Important | Item 11; grounding D4 | `frames.cjs` (required by `kit.cjs`, packed by `colab.sh`) takes `percentile`, `summary`, `gpuOf` and `VIEWPORT` from `redraw.cjs`, and `shoot.cjs --self-check` draws through `render.py:host_document` and `ngsolve.webgui` | Fixed: item 11 moves the four into `frames.cjs`, `kit.cjs` taking `VIEWPORT` from it; `shoot.cjs --self-check` writes, in Node, a WebGL2 page setting `__nanopnp_viewer` from a read pixel; both files named in item 11 and grounding D4 |
| 6 | Important | D2; item 3 | Setting a user's theme beside `state.setTheme` left `state.theme()` and `chosenTheme` stale and emitted no `theme`, so views kept their colours, and the system's light-or-dark change removed `data-theme`, dropping the user's colours | Fixed: `applySettings` calls `state.setTheme(name, user)`; `state` keeps the name, sets `data-theme` to the base, `data-user-theme` and the style text, and emits `theme` when the base or `css` changed; the media listener re-applies only a theme following the system; grounding D2 states `setTheme`, its listener and the views redrawing on `theme` |
| 7 | Important | Item 4 | Moving `size_text` left VER-88's row `gui/web/settings_page.py:size_text: AssertionError` stale and the new raise unlisted | Fixed: item 4 renames the row to `numbers.py`'s and names `errors.py`; grounding D3 states the row and the check |
| 8 | Important | Item 4; VER-102 (y) | Nothing re-read `store` after a clean-up, whose write named `frame:log` alone, and `usage` is costly to read on every log change | Fixed: `store-clean` names `frame:log` and `frame:store`; Settings reads `store` as it opens and on `frame:store` alone; VER-102 (y)'s browser oracle checks the line's new size after a clean-up; grounding D3 states `usage`'s cost |
| 9 | Important | Item 3; VER-102 (x) | The `theme` read built `{**shipped()[base]...}` for any name, so a deleted or invalid theme file made every read raise; `theme-colour` had the same gap | Fixed: the read answers None where `load(name)` is None, and `theme-colour` refuses a name `load` lacks; D2 says such a theme follows the system; VER-102 (x)'s side oracle deletes the file and checks both; grounding D2 states `load`'s None |

## The caps

After the fixes: 3,824 words in the plan (at most 3,850), 1,649 outside *Grounding* and *Implementation details* (at
most 1,650), 1,021 in the details (at most 1,100), the In brief 249. Prose in the In brief, the status line and
D1 to D7 was trimmed to fit; D5's list of `ProjectRuns`' leaving methods stays in item 9's details, D1's three
restorations in item 2's, and D2's `ColorField` in item 3's. No check or grounding fact was dropped.
