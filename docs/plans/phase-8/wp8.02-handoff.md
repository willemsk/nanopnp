# WP8.02 hand-off, ship at item 10 (D9's round)

## Step

Ship, item 10. PR #758, head `2ddf92b2`, green, reviewed, recorded. Nothing of item 10 is written yet: the round
needs a ruling the author's words do not give, so the helper handed back `ASK`.

## Done

Nothing new beyond this note.

## Measured

Numbers the previews carry (the report, `docs/design/trial/map-report.md`): container, no card, C2 median: `canvas`
30.3 ms, `vtk` 63.9, `heatmap` 29.7 and `contour` 30.7 (each one unchanged step, missed), `mesh3d` 266.5 (missed).
T4: drag 29.6 ms on `canvas` and `vtk`, zoom 47 ms on both; Plotly's zoom 172 to 447 ms, `mesh3d` 140. Bundle:
`fields` plugin 4.88 to 5.75 MB with vtk.js (+0.87 MB). Walk: 29 pass, 1 not applicable on each new route; 1.4.5
passes.

## Decided

The author's word, after trying the page (the main session told him: with a card all three feel alike; without one
canvas ~30 ms, vtk.js ~64 ms, Plotly misses C2 on an unchanged step; under heavy zoom on the card Plotly up to
324 ms, the others ~47 ms; its lean was vtk.js, passes everywhere, Kitware upstream, +0.87 MB, could carry flat
maps and 3D views with real text): "OK. That makes the choice for WebGL obvious. I also see clear use for more 3D
graphics acceleration down the slide for rendering movies etc."

Taken as ruled: vtk.js (WebGL) draws the rebuild's (r, z) maps. Not yet ruled: K4's `mesh3d` route, Plotly's reach,
and whether WB-57 names vtk.js for 3D views as well as maps.

## Open

The three questions of the `ASK` hand-back.

## Next

On the answer: record RUL-8.02-3 (the author's ruling, citing his words and what he weighed) in
`specification/history/wp8.02-the-alternative-measured.md` and its `.holds.yaml` (RUL-P8.2-12 loses `open:`;
RUL-8.02-1 and -2 read `spent`); amend WB-57 in `docs/design/workbench.md` (rulings row, renderer table row *Plots
and (r, z) views*), `specification/05-software-design/06-architecture-decisions.md` (front end NOTE, *Renderers*,
line 155) and `specification/02-product-overview.md` (line 86); set REV-8.01-2 and REV-8.01-1 `fixed` in
`docs/project/review/`; `git rm -r spikes/wp8.02` and name the last commit that touched it
(`git log -1 --format=%h -- spikes/wp8.02`) in the report; write the numbers into
`knowledge/07-software-stack/05-gui-and-packaging.md` (with a `knowledge/log.d/` note); tick item 10 with its Outcome,
update `docs/plans/phase-8/current.md`; delete this note; commit `docs: WP8.02 ruling recorded`. Any code edit goes
to `np-builder` as `WORKER`. Run `uv run just docs` before handing back (`land: yes`).
