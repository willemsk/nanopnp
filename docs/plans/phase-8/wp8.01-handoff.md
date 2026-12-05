# WP8.01 hand-off

## Step

Implement, item 8: the first run read, its faults fixed and each checked by its mark alone. This helper hands
back a `RUN` of `kit.sh` with `NANOPNP_KIT_OUT` unset, the second measured run, about 15 minutes; item 8 ends
with its results.

## Done

- `467c8bd fix: the trial's own faults the first measured run found (WP8.01 item 8)`, with item 8's first
  Outcome in the plan (unticked).
- This note: `docs: WP8.01 hand-off, implement item 8`.

## Measured

- First run (`<git dir>/wp8.01/results/container.json`): in item 8's Outcome.
- After the fixes, each mark alone on a server at port 8830: K3 17 of 17 in each theme; K1 0 of 12 runs failing
  (full phase); K2 0 of 24 (full phase); K7 94.9 ms median, 126.8 ms p95, 0 lost; C2 on `heatmap` 27.8 ms
  median, 46.2 ms p95, 1 step of 100 unchanged; C1 on `heatmap` 0.66 and 0.68 s; P2 50.1 ms median, 62.3 ms
  p95. Not run alone since the fixes: the failcheck phase's K1 and K2, C1 and C2 on `contour` and `mesh3d`,
  K5, K6, K9 to K11, C3, P1, P3.

## Decided

- The build: the host, the five wheels and `spikes/wp8.01/.venv` are rebuilt at `467c8bd`; no rebuild before
  the run. After a plugin's edit: `cd spikes/wp8.01/host && npm run plugins && bash ../env.sh`; after the
  host's, `npm run build` first.
- Mol*'s two gaps are closed by a rule of the molecule plugin's own sheet, no Mol* file changed. RUL-P8.2-9
  names options, a contribution upstream or a kept patch: item 11's report counts the rule as K8 counts a
  patch, and names the logo's missing name as the issue to send upstream.
- C2's one unchanged step is the drag's first 4 px move, under plotly.js 4.3.1's 8 px `MINDRAG`, which no
  option sets: `kit.sh` will report C2 as missed and choose no route. That is left as measured (RUL-P8.1-8):
  item 11's report puts it to the author with the numbers; the protocol is not changed.
- On the 2D routes the map's contours, mesh and cut line are the fields plugin's `LineOverlay`, a canvas over
  the plot area; the contours are the corner triangles' isolines, as on `mesh3d`.

## Open

None.

## Next

Read the run's log and `docs/design/trial/results/container.json`, then complete item 8 in
`docs/plans/phase-8/wp8.01-the-kits-trial.md`: add the second run's numbers to its Outcome, fix only a new
fault of the trial's own (checked by its mark alone, then another `RUN`), else commit the results file with
the tick, and go on to item 9 (`NANOPNP_COLAB_ADC` must be in the session's environment, or hand back for it).
