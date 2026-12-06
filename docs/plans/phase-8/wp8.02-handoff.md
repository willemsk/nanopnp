# WP8.02 hand-off

**Step.** Implement: items 1 to 5 of [the plan](wp8.02-the-alternative-measured.md) are ticked and landed
(`974b4da`). Item 6, the measured runs, is handed back as a `RUN`; this note waits on its logs.

**Done.**

- `a800b89 docs: tick WP8.02 item 1, the fixture solved again`
- `01323e0 feat: the map's renderer seam, furniture and gestures (WP8.02 item 2)`, `6a6621a` its tick
- `405792d feat: the canvas route and its raster worker (WP8.02 item 3)`, `6a2f5c0` its tick
- `bfcef67 feat: the vtk route (WP8.02 item 4)`, `4ee960e` its tick
- `37e01f7 docs: tick WP8.02 item 5, the compaction checkpoint`
- `974b4da docs: WP8.02 hand-off, implement items 1 to 5`
- This note.

**Measured.**

- The plan: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.09 M out, 6 M cached,
  claude-opus-5-5 0.03 M out, 4 M cached.
- Implement, items 1 to 5: 1 session, 2 sub-agents, 1.4 agent hours, 1 touch; claude-opus-5-5 0.10 M out,
  16 M cached.
- Reading before the first edit: item 1's helper 9,129 words; items 2 to 5's helper 4,655 words.
- The fixture's `RUN`: 36 minutes of machine time (08:14:11Z to 08:49:54Z); its walk 2,143 s, `trial`'s solve
  1,941 s at 109,694 triangles.
- One page each, in the container: C1 canvas 389 ms, vtk 703 ms; C2 median and p95 canvas 30.5 and 47.9 ms, vtk
  64.7 and 95.0 ms; no step unchanged on either.
- The canvas route's crisp bitmap: 40 ms. The `fields` bundle: 5.75 MB with vtk.js.

**Decided.**

- The vtk route's mesh layer is `edges` as an actor of lines at opacity 0.35 with `setForceOpaque(true)`, not the
  surface's edge visibility; the plan's *Item 4* and its Outcome say why.
- `probe()` of a map gains `crisp_ms`, the canvas route's last crisp bitmap, for the report's D4 number.
- The untracked build is ready in `spikes/wp8.02/`: `.venv` with the five wheels of `bfcef67`, `host/dist`,
  `wheels/`, each plugin's `node_modules`. `.claude/scripts/gui/node_modules` holds axe-core. Rebuild only after
  a source change: `npm run build` in `host/`, `npm run plugins` there, then `bash spikes/wp8.02/env.sh`.
- `kit.sh` writes the results file into a tracked folder; the `RUN` sends it under the git folder through
  `NANOPNP_KIT_OUT` (`.git/wp8.02-results/`), and the next helper copies it into `docs/design/trial/results/`.

**Open.** None.

**Next.** The prompt names the logs `.git/wp8.02-kit-canvas.log` and `.git/wp8.02-kit-vtk.log`. In
`/home/user/nanopnp`: check the vtk log's last line reads `exit 0`, and each log's mark lines at its end; then
`cp .git/wp8.02-results/container-canvas.json .git/wp8.02-results/container-vtk.json docs/design/trial/results/`.
Tick item 6 in `docs/plans/phase-8/wp8.02-the-alternative-measured.md` with an Outcome that gives C1 and C2 by
route (read from `container-canvas.json`, which times all five), the drag and the zoom apart, and every other
mark on `canvas` and `vtk`. Commit both results files and the tick as `docs: tick WP8.02 item 6, the measured
runs`. Where a mark fails on the trial's own code, fix it, and hand back a `RUN` of that mark again (the plan's
*Item 6*: both runs whole on the report's tree). Then item 7.
