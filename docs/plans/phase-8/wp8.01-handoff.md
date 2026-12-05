# WP8.01 hand-off

## Step

Implement, item 8: item 7 is committed and ticked. This helper hands back a `RUN` of `kit.sh` over the whole
trial, the first measured run, about 15 to 20 minutes; item 8 starts from its results.

## Done

- `6942f53 feat: the trial's measures, kit.sh, kit.cjs, frames.cjs and exact.py (WP8.01 item 7)`
- The tick of item 7, with its Outcome, and this note: `docs: WP8.01 hand-off, implement item 7`.

## Measured

- In item 7's Outcome: each mark's script run alone. The smoke run of `kit.sh`, 7 min; each server start
  warms for about 55 s, three a run.

## Decided

- The build, the server and Playwright as the last note said. The host and the five wheels are built and
  installed in `spikes/wp8.01/.venv` at `6942f53`: no rebuild is needed before the run. After a plugin's edit:
  `cd spikes/wp8.01/host && npm run plugins && bash ../env.sh`; after the host's, `npm run build` first.
- `kit.sh` runs the server itself on the port it is given; no other server may hold that port.
- One mark alone, against a server started by hand:
  `NODE_PATH=$(npm root -g) node .claude/scripts/gui/kit.cjs http://127.0.0.1:<port>/ --phase full --only
  k3 [--route <r>] [--json]` (marks `k1,k2,k3,k5,k6,k11,c3,p1,p3`; `--phase failcheck` with the three wheels
  of `failcheck/` installed), and `frames.cjs <url> --marks c1,c2,k7,p2 [--routes heatmap] [--route <r>]
  [--pages 1]`. Each takes 1 to 4 minutes; C2 is the slowest, about 2 min a route.
- Item 8's faults found so far, each the trial's own: in the dock, Tab from a tab does not reach its panel
  first (K3's `select-vertex`, then `set-r`); axe-core's `target-size` (map and cut), `link-name` (the
  molecule), `label-content-name-mismatch` ×18 and `scrollable-region-focusable` (the palette); K2's three
  buttons under 24 px in every state, and a layer checkbox; K7's 2 s on `heatmap`, where the map's cut mark
  redraw comes before the cut's line; the 2D routes' drag about 540 ms a step (the 110,000-triangle mesh
  layer in `scattergl` redrawn on each move).

## Open

None.

## Next

Read the run's results, `<git dir>/wp8.01/results/container.json` (its log `<git dir>/wp8.01-kit.log`), and
item 8 in `docs/plans/phase-8/wp8.01-the-kits-trial.md`: record the first numbers, fix the trial's own
faults above and what the run adds, each checked by its mark alone, then hand back a `RUN` of `kit.sh` again
with `NANOPNP_KIT_OUT` unset, so that it writes `docs/design/trial/results/container.json`, which item 8
commits.
