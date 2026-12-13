# Code review wp8.01: the kit's trial

2026-12-05 · PR #747, head `182aa1c` on base `d14348e` · scope: the package's diff, `git diff d14348e...182aa1c`
(141 files), against the plan [`docs/plans/phase-8/wp8.01-the-kits-trial.md`](../plans/phase-8/wp8.01-the-kits-trial.md),
QR-16, §8.2.53 BC13, REV-284, REV-287, RUL-P8.1-3 to RUL-P8.1-6, RUL-P8.2-9 to RUL-P8.2-13, RUL-8.01-1, RUL-8.01-2
and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (19
findings) as input · status: completed.

Checks run after the fixes: `tsc --noEmit` over the host and the `fields`, `table` and `volume` plugins; ruff over
`exact.py` and `server.py`; the server in FastAPI's test client with a plugin whose entry point raises, under
`--freeze` (the plugin listed with its error, `application/json` kept, the frozen file written) and with a raster of
1,000 cells (refused); `kit.sh`'s results step on a work folder holding a failed K3 and P1 (each a MISS, the rest
not measured); `exact.py points`. No `kit.sh`, `frames.cjs` or `colab.sh` run, no build of the spike, no pytest
beyond the commit hook's Tier 1, no `gate.sh run`, `--nightly`, benchmark or sweep. The diff adds no test, so none
was dropped. Line numbers are from the reviewed head.

## Findings

1 to 19 are the hunt's findings, in its order; 20 to 23 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `spikes/wp8.01/plugins/fields/src/index.tsx:256` | Axis 2 (QR-16; K3's keys; the page the author tries for K8). `element.addEventListener("plotly_relayout", …)` never runs: plotly.js 4.3.1's `Events.init` gives the plot its own emitter (`gd.on`, `gd.emit`) and dispatches no DOM event, read in the bundle. After a pointer drag or a wheel zoom, `MapView.range` keeps the range before the gesture, so an arrow, + or − works from it and the map jumps back, and P puts the crosshair at the stale centre. Confirmed. No measure caught it: `probe()` reads the shown range live, and K3 pans by keys alone | Fixed (`50e7070`): `MapView.follow()` registers the handler by `gd.on` after the first full draw, as `LineOverlay.set` does; `purgePlot` removes it with the plot |
| 2 | Nit | `.claude/scripts/gui/frames.cjs:202` | Axis 3 (RUL-P8.1-5: 33 ms on the card). C2's `drag` and `zoom` sub-results were judged against 100 ms on the T4 too. Confirmed: `t4.json` records `contour.drag.met` true at 57 and 77.4 ms and `mesh3d.zoom.met` true at 65 and 80.7 ms, against its own `line_ms` 33. The mark itself, the pooled result, was judged at 33 ms and misses, and the report quotes no sub-result's `met` | Fixed (`50e7070`): both sub-results take the machine's line. `t4.json` stays as the run wrote it; its numbers are right, and the phase's close measures again |
| 3 | Nit | `spikes/wp8.01/server/server.py:159` | Axis 2 (RUL-P8.2-5; the interface's "the others carry on"). `plugins()` let one entry point's error answer 500 on `/api/plugins` and stop `main()`'s mount loop, so one plugin broken in Python refused every plugin. Confirmed | Fixed (`50e7070`): a failing entry point is listed with its error, no folder and the version its distribution gives; the loader refuses it by that error. `plugin-interface.md` says so |
| 4 | Nit | `spikes/wp8.01/host/src/platform/loader.ts:48` | Axis 2 (RUL-P8.2-5). A plugin refused for a throw or a timeout is not unloaded: its registrations stay, and an activation past 10 s can still register. Confirmed | Fixed in the record (`50e7070`): `plugin-interface.md`'s *What each lacked* states it, as version 1 gives the host no way to undo a registration. The trial's loader leaves with the spike; the rebuild's interface is the later `/np-plan amend 8`'s |
| 5 | Nit | `spikes/wp8.01/host/src/frame/host-commands.ts:16` | Axis 2 (QR-16; WCAG 2.1.1). From outside every region Shift+F6 started at −1 and reached the region before last. Confirmed | Fixed (`50e7070`): F6 starts before the first region and Shift+F6 after the last |
| 6 | Nit | `spikes/wp8.01/host/src/platform/dock-a11y.ts:157` | Axis 2 (WCAG 2.4.3). Delete on a tab closed its view and left the focus on the body. Confirmed | Fixed (`50e7070`): the focus goes to the tab now current in that group, or to a current tab of another group where the group closed |
| 7 | Nit | `spikes/wp8.01/plugins/table/src/index.ts:70` | Axis 2 (D5; WCAG 3.3.1). `table:open` was enabled on the molecule (`structure`) and the outline (`contour`), the server answered 404 and the table stayed an empty box, the rejection unhandled. Confirmed | Fixed (`50e7070`): enabled only for a quantity the tree lists, as `volume:open` is; a cut that fails is said in an alert above the table |
| 8 | Nit | `spikes/wp8.01/plugins/volume/src/index.ts:258` | Axis 2 (P3). A `show()` that threw while playing left `looping` true, so Play never ran again. Confirmed | Fixed (`50e7070`): a failed frame stops the play and resets the loop; Play starts it again |
| 9 | Nit | `.claude/scripts/gui/colab.sh:68` | Axis 2 (RUL-8.01-1; the results are the record). Without `NANOPNP_COLAB_ADC`, the normal case its own message names, `failed login` wrote over `docs/design/trial/results/t4.json`, the committed measured run. Confirmed | Fixed (`50e7070`): a failure on the host's side writes `<machine>-failed.json` beside the results file |
| 10 | Nit | `.claude/scripts/gui/kit.sh:102` | Axis 2 (D7). A failing `exact.py points` left `points.json` empty, `kit.cjs` threw on its parse and the full phase recorded only `{"failed"}`, losing K1 to K3, K5, K6, K11, P1 and P3. Confirmed by reading | Fixed (`50e7070`): `kit.sh` checks the exit status and runs the phase without `--points`, C3 then not measured; `kit.cjs` records a mark that throws as `{failed, met: false}` and runs the next |
| 11 | Nit | `.claude/scripts/gui/kit.sh:115` | Axis 3 (K10: a gate that answers wrongly). Failcheck wheels that did not build were installed as a literal glob that failed silently, and K10 then read as the host's miss. Confirmed by reading | Fixed (`50e7070`): K10 is measured only with the three wheels built and installed, and reads not measured otherwise |
| 12 | Nit | `.claude/scripts/gui/kit.sh:41` | Axis 1. The EXIT trap called `halt` before the function was defined, and the checks at lines 45 to 48 can exit first. Worse than the hunt says: `halt` then resolves to `/usr/sbin/halt`, `systemctl` here, so an early exit asked the machine to halt. Confirmed | Fixed (`50e7070`): the function is `stop_server`, defined with `pid` before the trap |
| 13 | Nit | `.claude/scripts/gui/kit.cjs:107` | Axis 2 (D9's digest). Each shot's `page_errors` copied every error seen so far, so a later state carried an earlier one's. Confirmed | Fixed (`50e7070`): each shot names the errors since the shot before it, from the start of its page |
| 14 | Nit | `.claude/scripts/gui/kit.cjs:169` | Axis 3 (K2's protocol: both densities). `--only k2` reported K1 as `{runs: 0, met: false}`, and `--only k1` judged K2 on the comfortable density alone, which could pass. Confirmed | Fixed (`50e7070`): K1 and K2 are each judged only where asked |
| 15 | Nit | `.claude/scripts/gui/exact.py:59` | Axis 3 (C3). With fewer probes placed than points, `zip(strict=True)` raised and C3 read as a bare `{"failed"}`. The proposal to compare at `page["at"]`, the points the page says it probed, is refuted: the protocol reads "the same points" by `field_at`, and comparing at the requested points also fails a probe placed elsewhere | Fixed (`50e7070`): a count mismatch is `met: false` with both counts; the comparison stays at the requested points |
| 16 | Nit | `spikes/wp8.01/server/server.py:185` | Axis 2. Under `--freeze` each `/api/` answer was rebuilt with `media_type=None` from Starlette's streaming response, losing its Content-Type. Confirmed in the test client | Fixed (`50e7070`): the answer keeps the response's headers |
| 17 | Nit | `spikes/wp8.01/server/server.py:211` | Axis 2. `grid` was cached on a client's `cells`, 1,000 to 4,000,000, each value held for the server's life, and a raster asked during `warm()` computed the same grid again. Confirmed by reading | Fixed (`50e7070`): `/api/raster` takes the interface's 250,000 cells alone, and one lock serialises the slow reads, so a request waits for the grid `warm()` is computing |
| 18 | Nit | `spikes/wp8.01/plugins/fields/src/index.tsx:323` | Axis 2. A cut fetch that failed once left "The data did not arrive" after later fetches succeeded. Confirmed | Fixed (`50e7070`): a cut that arrives clears the error, and a stale fetch sets none |
| 19 | Nit | `.claude/scripts/gui/exact.py:27` | Axis 1 (`.claude/rules/python.md`, *Imports at the top of the module*: `numpy` is imported inside the function). Confirmed | Fixed (`50e7070`) |
| 20 | Important | `docs/design/trial/report.md:13,37`, `docs/plans/phase-8/wp8.01-the-kits-trial.md:5`, `docs/plans/phase-8/current.md:12`, `docs/design/trial/criteria.md:3` | Axis 2 (the Phase 8 plan's K4: "Each A and AA criterion is pass or not applicable"; RUL-P8.2-13: "none is argued again once it is known"). The walk reads 37 pass, 1 fail (1.4.5) and 17 not applicable, and the report counts K4 among "fifteen marks pass" as "Pass on the routes used". The mark's text scopes no route; `mesh3d` is offered in every map's Route list ("Triangles"); and D4 chose no route, since none passed C1 and C2. The author chose to keep 1.4.5 failing ("Fix all the rule allows"), which leaves the fail as measured; no record shows a ruling that K4 passes. By its registered text K4 misses, and the count is fourteen. Confirmed against the mark; whether the author's choice ruled the mark is a doubt only the author settles | Left to the author: relabelling moves the marks' count and the record of a mark. *Recommendation:* rule it at the verdict. Either K4 misses on `mesh3d` alone, fourteen pass, and the report says that the fix is the route's (WP8.02's renderer, or the route dropped, as RUL-P8.2-12 puts a library's gap); or the author rules that a route no mark chose is outside K4, recorded as a ruling of WP8.01's record, and the report cites it |
| 21 | Nit | `.claude/scripts/gui/exact.py:74` | Axis 3 (a gate's plausible wrong answer). `met` held where every point lay outside the domain and both sides were null, with nothing compared: a C3 pass on no value. Not hit at the seed used, whose 20 points are all inside | Fixed (`50e7070`): at least one compared value is needed |
| 22 | Nit | `docs/design/trial/plugin-interface.md:51`, `spikes/wp8.01/server/server.py:296` | Axis 3 (D5; QR-13). `/api/field3d`'s `frame` scales the solved potential by (frame + 1)/8 for the playback, and the volume shows each frame with the quantity's label and unit; only frame 8 is the solve. The interface page, which the rebuild starts from, called the answer "the solved field". Confirmed | Fixed in the record (`50e7070`): the page's row says that only the last frame is the solved field and the others are no value of it. The spike leaves at item 12 |
| 23 | Nit | `docs/design/trial/report.md:26,47` | Axis 2 (the report's numbers against `results/`). C2's row said 93 timed steps; `mesh3d` timed 94 in the container. K1 to K3's numbers are the rerun at `f50b49d`, which no results file holds: `container.json` gives 0 of 14, 0 of 28 and 17 of 17 at `804dba0`, both passes. Confirmed | Fixed (`50e7070`): the row says 94 on `mesh3d`, and the machines' paragraph says that the criteria's walk records the rerun and no results file holds it |

The fix commit is `50e7070` (`fix: close the review gaps in the kit's measures and the trial`). This report is its
own commit.

## Checked and found true

- **The report's numbers against `results/`.** Every other number in the seventeen rows and the C2 table matches
  `container.json` or `t4.json`: K5's selections, idle requests and finish; K6's three groups, 64 px and 0 px; K7's
  100 and 126.6 ms over 20 counted of 23 typed cuts; K9's hash `225318c6…` before and after, 21 and 33 commands,
  the bundles and the one origin; K10's three refusals and no page error; K11's counts and 50 to 57; C1's ranges on
  both machines; C2's medians and p95s, pooled and by gesture, and its unchanged steps; C3's 20 placed and 0
  relative to 0.4305 V; P1's draws 22 and 25; P2 on both machines; P3's 25.7 frames a second and two live
  contexts. The raw step lists bear out the report's prose: on the container's raster 18 of 37 zoom steps under
  50 ms and 19 from 121.4 to 213.4 ms; on the T4's raster 55 of 56 drag steps within 33 ms.
- **The renderer.** `t4.json`'s renderer names the T4 and no SwiftShader, so `on_card` and the 33 ms line hold
  (RUL-P8.1-5); the container's names SwiftShader.
- **The seventeen marks against their protocols.** `kit.cjs`, `frames.cjs`, `exact.py` and `kit.sh` measure each
  mark as the plan's *protocols* table says: K1's five tags in seven states and both themes (14), K2's both
  densities (28), K3's 17 actions of `keyboard.json` in the listed order with the ring and topmost checks and the
  200 presses each way, K5's two pages of one context, K6's 2 px, K7's 23 cuts less three warm-up, C1's five fresh
  pages, C2's 60 moves and 40 wheel steps with an unchanged step a miss, C3's `default_rng(801)` points read by
  `field_at` in its own process, P2's 30 steps of 4 px. A mark that cannot run reads not measured or MISS, never
  pass. C1 reads pass on every route as no route was chosen; the report says so.
- **The criteria's walk (RUL-P8.1-6).** 55 rows, 31 A and 24 AA: 37 pass, 1 fail, 17 not applicable, each with its
  evidence, and the statement that no person with a screen reader tried the view.
- **REV-8.01-1.** Its account matches `frozenName` in `shared/web/api.ts` and `frozen_name` in `server.py`, and
  the plan's item 11; it records an item for the package that first freezes a page, and the repository's build is
  unchanged.
- **RUL-8.01-1.** `colab.sh` writes the secret's first JSON object to a file opened `O_EXCL` at mode 600 in a
  folder made under `umask 077`, names it by `GOOGLE_APPLICATION_CREDENTIALS`, runs the tool with `--auth adc` and
  deletes the folder on exit; the wheel is checked by its full sha256.
- **RUL-P8.1-4 and RUL-P8.2-11.** The view is in `spikes/wp8.01/`; nothing under `src/`, `tests/`, `data/` or
  `examples/` changed; the kept scripts, the report, the criteria and the interface are outside the spike. The
  package adds no test (§8.2.13 N1) and no page to the guide: `design/trial/` is in `exclude_docs`.
- **RUL-P8.2-9.** No file of Mol*, Plotly or Lumino is changed; the report counts each gap closed by the trial's
  own code and puts to the author whether that meets "a library's own options".
- **Standards.** No backend import, no gmsh, no Triangle, MeshPy or TetGen; axe-core is a development dependency of
  `.claude/scripts/gui/` alone. `shoot.cjs` and `redraw.cjs` export what they share without changing their own
  runs. The knowledge concept has its front matter, sources and `[verified]` marks with a footnote; the log line is
  a note under `knowledge/log.d/`.
- **The fixture (D1).** `trial.case.yaml` differs from example 07's case in `name` and `size_scale` alone.

## Not assessed

- The spike's fixes in a browser: they were type-checked, not built or driven, and the measured numbers predate
  them. None touches a path a mark measured but finding 1's handler, which runs after a pointer gesture that K3 does
  not make. The published page is a copy of the earlier build and carries none of them.
- The measures' changes end to end: `kit.sh`, `frames.cjs` and `colab.sh` were not run, as the review runs no
  benchmark. Their results step and `exact.py` were exercised as above.
