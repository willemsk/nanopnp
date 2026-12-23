# Code review wp8.15: the performance package, the plan's review

2026-12-23 · PR #1047, head `0a6d391` · scope: the plan
[`docs/plans/phase-8/wp8.15-the-performance-package.md`](../plans/phase-8/wp8.15-the-performance-package.md) and its
amendments (VER-124, the traceability matrix's rows of FR-27 and FR-31, WB-146, WB-147, the ruling record and the
Phase 8 plan's WP8.15 entry), against `SPECIFICATION.md`, RUL-8.15-1 to RUL-8.15-3, RUL-P8.3-7, RUL-P8.1-5, REV-258,
REV-8.28-3, criteria 6, 7, 14 and 16 of the Phase 8 plan and `np-plan/wp.md` · reviewer: the main session of
`/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Fable 5.2 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `0a6d391` (`web/src/platform/workspace.ts`'s
`ViewWidget`, `lay`, `layoutChanged`, `show`, `embed` and `drawings`; `web/src/platform/workbench.ts`'s wrapper of
the server; `web/src/platform/server.ts` and `web/plugins/views/source.ts`; `web/plugins/views/map/draw.ts`'s
`setScene`, `restyle`, `layer`, `coloured`, `spanOf`, `mapped` and `dispose`; `map/view.ts`'s read and theme
listeners; `molecule/view.ts`'s `show`, `load` and `loading` chain; `gui/web/study.py`'s `_Kept`, `planned`,
`preflight` and `forget`, and `planned`'s five callers in `suites/study.py`; every suite's topics;
`suites/analysis.py`'s *Solve removed* note; `gui/workbench/follow.py` whole; `frame.py:clean_store`;
`io/store.py`'s `_remove`, `remove`, `evict`, `get` and `atomic_write_bytes`; `suites/molecular.py`'s `scene` and
`file` and `gui/web/molview.py`'s `structure_text` and `source_text`; `api/project/studies.py:clone` and
`gui/web/states.py:_solve`; `.claude/scripts/gui/render_workbench.py`'s `install_boards`, `fixture_folder`,
`project_folder`, `build_project`, `start`, `resolve` and `measure`; `solved.py`, `colab.sh`, `colab_t4.py`,
`frames.cjs` and the four states files; `pyproject.toml` and `uv.lock` for Playwright and Pillow). Two libraries'
sources read at the pinned versions: Lumino 2.11.0's `docklayout.ts`, `dockpanel.ts`, `widget.ts` and `layout.ts`,
and vtk.js 38.2.13's `Rendering/OpenGL/Texture.js` and `Rendering/Core/Texture.js`. The plan's words counted by
section. No test and no gate: the land gates the tree.

## Findings

All seventeen are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the
code, and none changes a ruling. The reading of "A, with a toggle for B in options." (RUL-8.15-3) is not a finding:
it stays the one point that the plan's summary puts to the author.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 322; item 10; D5 | A view rested in a suite that the user left would stay blank on return: the plan woke a view in `ViewWidget.onAfterShow` alone. Confirmed in Lumino 2.11.0: `DockLayout.restoreLayout` realises the tab bars, whose `currentChanged` calls `show()`, before `attachWidget`, and `Widget.show()` sends `after-show` only to an attached widget. The returning view gets `after-attach` and the layout's resize | Fixed: `ViewWidget.resize()`, the one path that every show ends in, wakes before it resizes, and `onAfterAttach` calls it for a mounted widget. The budget's pass runs in `layoutChanged` and stamps visible views there. D5's grounding is corrected, and VER-124 (i) and its test return both by a suite change and by a tab |
| 2 | Important | Line 312; item 8; D3 | A kept layer would keep its old colour range. Confirmed: `coloured` sets the mapper's range from `head.bars[bar].span`, which is in neither the layer's JSON nor its arrays, and `restyle` never sets it | Fixed: `restyle`, which runs at every read, sets each mapper's range from the bar's span. VER-124 (g) and the map's test assert a read whose span alone changed |
| 3 | Important | Line 312; item 8; D3 | A kept layer could stand at a wrong height or stay visible when hidden. Confirmed: `setScene` writes `(index + 1) * STEP_Z` into each layer's points and applies `shown(layer.id)` only to the actors it makes | Fixed: the signature holds the layer's height, so a layer whose place moved is built anew, and `setScene` sets every layer's visibility, kept or made. VER-124 (g) and the test assert both |
| 4 | Important | Line 317; item 9; D4 | The texture's recipe would throw and then draw the grid mirrored in z. Confirmed: `mapped` returns a `Uint8Array`, which `ImageData` refuses, and vtk.js 38.2.13 uploads `jsImageData` with `flip: true` | Fixed: the bytes are wrapped in a `Uint8ClampedArray`, and the points at the first z edge take t = 1. VER-124 (h)'s grid holds six different values, so a mirrored map fails |
| 5 | Important | Line 304; item 6; D7 | Sweep's *Points* and estimate would go on forecasting from the store as it was. Confirmed: `planned` keeps the plan and its forecast under `(_texts, linked, ended)`, with no `cleaned` | Fixed: `planned` takes `cleaned` as `preflight` does, and its five callers pass `Opened.cleaned`. VER-124 (f) and `test_gui_study_side.py` assert the forecast |
| 6 | Important | Line 304; item 6; D7 | Analysis was left out of `frame:store`, though RUL-8.15-3, WB-147 and VER-124 (f) say each suite's tools and views. Confirmed: its form says *Solve removed* from `AnalysisModel.state(run)`, and its `SCENE_TOPICS` hold no `frame:store` | Fixed: Analysis is the sixth suite of item 6, with a sixth row of side tests that also asserts the note after another store object evicts the solve |
| 7 | Important | Line 305; item 6; D7 | With the setting on, the workbench's own clean-up would be named again within 5 s, since nothing took the folders' listing anew. Confirmed: `Follow.settle` takes stamps only | Fixed: `StoreFolders.take()` reads the listing with no answer whenever the mark is named or settled and when the setting turns on. VER-124 (f) and `test_gui_follow.py` assert `clean_store` with the setting on |
| 8 | Important | Line 306; item 6; D7 | A folder of entries deleted whole would be missed, the commonest deletion by hand. Confirmed as a gap of the plan's rule, which listed a folder only where its time moved | Fixed: a remembered folder that held a name and is gone is a removal, which covers a schema's folder and `artefacts/`. The test removes each |
| 9 | Important | Line 348; item 3; D1 | The keys held would never reach the server. Confirmed: a plugin's `server.arrays` is the wrapper in `web/src/platform/workbench.ts`, which passes two arguments | Fixed: the file is in D1's grounding and item 3, and the wrapper passes the answer held |
| 10 | Important | Line 298; item 5; D6 | The `source` address would carry the built structure's stamp while Prepare previews a typed placement. Confirmed: `scene` then draws and hashes `source_text(placed[0])` | Fixed: `source_text` keeps its text by path, time and size, and the scene takes `source_stamp(placed[0])` there. VER-124 (d) and the test replace the file |
| 11 | Important | Line 323; item 10; D5 | The plan did not say what a resting view does with a read. Confirmed: a hidden view's `Source` and theme listener still call `setScene` and `restyle`, and the molecule's `show` awaits `canvas3d.didDraw` inside the `loading` chain | Fixed: a resting `Drawing` keeps the newest scene, look and camera and touches no vtk.js object; the molecule's `rest` joins `loading`, and its `Source` keeps the newest scene and starts no `show`. A context that the browser takes from a hidden view rests it. VER-124 (i) and the tests assert a topic and a theme heard while rested |
| 12 | Important | Line 263; item 1; D8 | `big`, cached and copied like `pore`, would hold runs that point into the cache. Confirmed: `solved.py` and `BUILT_IN_PLACE` say that a solved project's records name their folders whole, and `build_project`'s rename moves a project as a copy does | Fixed: `big` is served where it was built (`SERVED_IN_PLACE`), built straight into its cache folder and marked by a file `built`; the mark types the seed back |
| 13 | Important | Line 261; item 1; D8 | The recipe gave every clone the 1,000-point sweep and named no study for the sample. Confirmed: `clone` copies the sweep file, and a study has one | Fixed: the study is cloned first; the first study takes the solved sweep and `study-50` the sample |
| 14 | Important | Line 301; item 6; D7 | A clean-up that removes entries and then fails would leave no mark, and a failed write of the mark would fail a clean-up that had worked. Confirmed: `_remove` raises `StoreError` partway, and `clean_store` reports an `OSError` as a refusal | Fixed: the mark is written in a `finally` wherever an entry went, and a failed write is logged. VER-124 (e) and `test_store.py` assert both |
| 15 | Important | Line 267; items 1, 2; D9 | `--measures fine` could not run from `frames.cjs` alone. Confirmed: `measure` starts `spec["measures"]["server"]` only, and `resolve` gives a `url` and `steps` to the top-level `measures` alone | Fixed: `--measures <name>` is `render_workbench.py`'s; it puts `named_measures[name]`, an entry with its own `server` and `steps`, in place of `measures` before the server is chosen. `frames.cjs` needs no flag |
| 16 | Important | Line 264; items 1, 13; D10 | The card's run would stop at `git rev-parse`. Confirmed: `resolve` calls `fixture_folder` for every states file with `measures`, with `check=True` | Fixed: `fixture_folder` itself reads `NANOPNP_GUI_CACHE` and then calls no `git` |
| 17 | Important | Line 330; item 13; D10 | The pack lacked what the script needs. Confirmed: `render_workbench.py` imports `playwright.sync_api` and `PIL` at its top, the first a development dependency and the second brought only by the `structure` extra; `install_boards` crops two pictures outside the packed folder for both states files | Fixed: the VM's environment takes the wheel with its `gui` and `structure` extras and the Python `playwright`; the two pictures are packed, which leaves the states files' runs as they are; and the dry run executes the packed script from an empty folder outside the repository |

Fix commit: the commit that adds this report.

## The words

With the fixes the plan holds 8,354 words against a target of 3,500: 2,723 in the grounding, 1,937 in the
implementation details and 3,694 in the rest; before the review it held 6,424, with 2,009, 1,186 and 3,229. The
seventeen fixes added about 1,930 words: 710 of grounding facts on code that the plan had not read (how Lumino shows
a view again, the page's wrapper around the server, Sweep's kept forecast, Analysis's topics, what `--frames` starts
and resolves, what the kept script imports), 750 of steps (the budget's pass and a resting view, the folders'
listing, `big`'s order and place, the named measures, the pack) and 470 of decisions and verification rows. The
counts stand over the targets by RUL-p988-3: each added line is a choice that affects correctness, a required check
or a grounding fact, and none repeats another plan. The In brief holds 275 words.

**What the fixes moved besides.** VER-124 (d) to (i) are amended in the same commit with each assertion that a fix
adds. D12's estimate rose from 680 to about 825 minutes and the In brief's cost to 9 to 14 agent hours; the build
stays serial, since the one split saves at most a sixth and both sides record the answers again. The hidden view's
stamp is now the last pass in which it was seen, which is what "shown longest ago" asks. Item 13's dry run may need
a `RUN`, since it builds an environment. A view mounted by `workspace.embed` is outside the budget, which the
grounding now says. Open: the author's confirmation of RUL-8.15-3's reading, at the plan's merge.
