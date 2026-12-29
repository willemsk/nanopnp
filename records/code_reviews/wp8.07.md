# Code review wp8.07: Continuum

2026-12-10 · PR #810, head `43686d63` on base `ab14595a` · scope: the package's diff, `git diff ab14595a...43686d63`
(48 commits, 95 files), against the plan [`docs/plans/phase-8/wp8.07-continuum.md`](../plans/phase-8/wp8.07-continuum.md),
VER-105 (a) to (j), VER-102 (l), VER-103 (j) and (k), QR-12, QR-13, QR-16 and its NOTE, ADR-004's *Plugins*, IF-09,
FR-31, FR-34, WB-87 to WB-89, RUL-8.07-1 to RUL-8.07-3, REV-245 and REV-262 · reviewer: `np-reviewer`, Opus 5.5 at
high effort, with the session's `/code-review` hunt (10 findings) as input · status: completed.

Checks run: `uv run just web` after the fixes; `uv run pytest -n 4 --dist loadfile` over `test_gui_continuum.py`,
`test_gui_continuum_side.py`, `test_region_faces.py`, `test_region.py`, `test_exclusion_shell.py`,
`test_gui_views_others.py`, `test_gui_views_map.py`, `test_gui_screens.py`, `test_gui_viewmodels.py` and
`test_gui_frame.py` (256 passed), with `NANOPNP_REQUIRE_BROWSER=1` and the container's Chromium 1243 by
`NANOPNP_CHROMIUM`; `test_meso_charge.py` and `test_gui_physics_side.py` (8 passed); `ruff` and `mypy src/`. No
benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 10 are the hunt's findings, in its order; 11 and 12 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/gui/web/builds.py:448`; `suites/continuum.py:568` | Axis 2 (D1: "a build says stage k of N, its stage and start"). `_Build.stage` starts at the model's first own stage, `order` holds every stage the walk selects, and the walk posts a `Stage` for each, cached or not (`pipeline/run.py:_walk`): a continuum build read "stage 2 of N, Density", then "stage 1 of N, Ensemble". While the queue held it, the note said "Building". Confirmed | Fixed (`fad04e9`): `progress()` places a build at `order[0]` until the walk names a stage (`_Build.reported`); the note says "Waiting for the queue" while `began` is None. `build.stage` itself is unchanged, so a refusal before the first stage still falls on the model's own |
| 2 | Nit | `src/nanopnp/gui/workbench/suites/continuum.py:395` | Axis 2. A rebuild whose model forms no case raised in `build()` and was logged as an unexpected failure. Confirmed for the log. Refuted for the rest: the move's cancel is RUL-8.07-1's ("a move cancels the model's build in progress, whose values are no longer the file's"), and `region_handles` gives no grip where `case()` is None, so a held edit or a missing pair is what the form already says, on *Build region*'s `held` reason or in the problem's note | Fixed in part (`fad04e9`): `_rebuild` returns where `case()` is None, as where `build_held()` is set |
| 3 | Nit | `src/nanopnp/gui/workbench/opened.py:103` | Axis 1. `run_due` ran a grip's rebuild, a case resolved and a child started, on the server's loop. Confirmed. The race of two polls on `_MODELS` and the `Queue` is older than the package: `queue.tick()` has polled on the loop beside the thread pool's reads since WP8.04 | Fixed in part (`fad04e9`): the pump awaits `asyncio.to_thread(opened.run_due)`; the start time is now set whichever of `build()` and the pump comes first (12). Left to the author: one lock over `BuiltModel.poll`, `Queue.pump` and `Queue.tick`; *recommendation:* a review item for the package that next touches the queue, as it reaches every suite |
| 4 | Nit | `src/nanopnp/gui/web/plane.py:743` | Axis 2 (D5; the plan: "a model that supplies its mesh gets no handle"). `region_preview` drew a membrane from r = 0 and an arc the walk never reads, with "build it to see its domains", for a model whose Region row reads *supplied*. Confirmed | Fixed (`fad04e9`): the preview of a supplied mesh is empty, its note "The model supplies its mesh, so it has no region to draw." |
| 5 | Nit | `web/plugins/views/plot/view.ts:441` | Axis 2 (VER-103 (k): a row per interval). Plotly hovers a stepped series' closing point, index `x.length − 1`, past the table's rows: "no value", or the next series' row. Confirmed | Fixed (`fad04e9`): `name()` clamps the sample to `samplesOf(series) − 1`, so the closing point names the last interval |
| 6 | Nit | `src/nanopnp/gui/workbench/suites/continuum.py:563` | Axis 2 (RUL-8.07-3) | Refuted: of the checks worded with no field, the region's grid, a domain of another name and the mesh's own carry no case path; the pore shape's drawing checks carry `geometry.pore.shape`, and RUL-8.07-3 words them as "a check of the drawing itself … which no value causes", so a link to a value would contradict the note's own sentence |
| 7 | Nit | `src/nanopnp/geometry/region.py:333`, `:542`; `src/nanopnp/gui/web/checks.py:152` | Axis 2 (RUL-8.07-3: "what is wrong with the measured numbers"). (1) `plane_z_nm` was `z + centre_z_nm`, the structure frame, where Region draws the faces at ±t/2 and the library's own message gives the model frame. (2) `_check_inside_reservoir` runs on the ion-exclusion ring too, where the note said "A point of the pore". Confirmed both | Fixed (`fad04e9`): `plane_z_nm` is the model frame's; the ring's check adds `offset_nm` to its numbers, and the title and sentence name the ion-exclusion shell where it is present. The library's messages are unchanged |
| 8 | Nit | `src/nanopnp/gui/workbench/suites/continuum.py:841` | Axis 2 (VER-105: "every value it shows is the library's"). A grip's text went through `handle_value`, rounded to 0.01 nm, and a stored value rounding to 0 made it raise, failing the whole `marks` read. Confirmed | Fixed (`fad04e9`): the text is the file's value, `2·|at|` for a face and `at` for an edge or a wall, exact for the half the server set; `marks` no longer calls `handle_value` |
| 9 | Nit | `src/nanopnp/gui/web/meso.py:111`; `study.py:85` | Axis 1. Both overrode `_resolved` uncached, so the base's `_selected`, `_walked` and `_artefacts` resolved again within one keyed read. Confirmed | Fixed (`fad04e9`): the overrides go; each `resolved()` returns the base's cached `_resolved()` |
| 10 | Important | `tests/tier1/test_gui_continuum_side.py`; `tests/tier1/test_region_faces.py:94` | Axis 1 (§8.2.13 N1, N5: "input-validation refusals and message wording, CLI and GUI wiring … every repository self-check that is not a guard"). Of the side's 11 tests, nine test a form's fields, a write and its reset, a grip's written value and a refused grip, a build's row states, a refusal's wording, the wording table's coverage of the library's criteria, Region's drawing, a band's outline and the histogram's table, and a read's resolve count; VER-105 holds what the browser shows of each. `test_region_faces_unite_…` adds to the first test only the names' order, the pick's display order. Confirmed. The plan's *Verification* row listed the file as a core mechanism; N1 governs | Fixed (`6161e7a`): the ten are dropped; kept are the grip's pause rebuilding the region with a second move cancelling it (the walk's cancellation) and the probe's element (the mesh's quality at a located point). The plan's row says so |
| 11 | Nit | `src/nanopnp/gui/web/plane.py:720` | Axis 1 (§8.4.2). `handle_value`'s docstring refused "a length of 0.01 nm or less", where the code refuses one that rounds to 0 or less, and writes 0.01. Confirmed | Fixed (`fad04e9`) |
| 12 | Nit | `src/nanopnp/gui/web/builds.py:530` | Axis 2 (D1: a build says its start). `start()` set `began` only where `held.build` already held the process; the pump on the loop can start the entry between `queue.add` and that assignment, leaving the start unsaid. Confirmed by reading | Fixed (`fad04e9`): the start is kept in the closure and set on the build by whichever comes second |

The test commit is `6161e7a` (10) and the fix commit `fad04e9` (1 to 5, 7 to 9, 11, 12). This report is its own
commit. Open: the lock over the queue's polls (3), left to the author.

## Checked and found true

- **The physics axis.** No weak form, flux, boundary condition or tolerance changes. The gates gain `criterion` and
  `numbers` and keep their comparisons and messages; `MeshQualityError` sets `criterion` to its gate's name. The
  numbers' units are those their names state, `_nm` in nm, a quality bare. `region_faces` chains a face's sampled
  edges within `CHAIN_TOL_NM`; its test holds each name's even-odd area to the record's `face_areas_nm2` less each
  arc's chord deficit `R²/2·(θ − 32·sin(θ/32))` at `GRAPH_AREA_RTOL`, an independent route that a wrong chain or
  a fluid face lost would fail. `mesh_element_at`'s barycentric test uses `BARYCENTRIC_TOL`, and VER-105 (g) holds
  its two qualities to 10⁻¹² against `4√3·A/Σℓ²` and `2·r_in/R_circ` from the element's corners.
- **The handles.** `handle_value` gives `t = 2·|at|`, `R = at` and the pore's radius `= at`, rounded to 0.01 nm, and
  refuses one that rounds to 0 or less (`Value > 0.`). The faces stand at ±t/2 in the model frame, as stage 5 builds
  them (`to_model_frame`); a held path and a supplied mesh get no grip.
- **RUL-8.07-1.** `handle` writes, dismisses, cancels the model's build and sets `later` at 0.5 s; a later move
  replaces the key's call; `_rebuild` waits at 0 s while a cancelled build ends; a typed value starts no build.
- **The stepped series.** `scenes._rows` and `textsOf` drop the closing x of a stepped series alone, and a shared
  table needs the same `steps` on every series.
- **The layering.** `suites/continuum.py`, `checks.py` and `plot/data.py` import no backend and no NiceGUI;
  `physics/` is untouched.
- **The records.** RUL-8.07-1 to RUL-8.07-3 have their lines in the holds file; WB-87 to WB-89 stand in the design
  document; VER-105, VER-102 (l) and VER-103 (j), (k) are in the specification; REV-245 reads `status: fixed`,
  REV-262 `accepted` with its *Fixed in part* note for Continuum's Exposed values, and REV-8.07-1 `deferred` to
  WP8.16.
