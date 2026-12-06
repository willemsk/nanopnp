# WP8.02 hand-off

**Step.** Implement: items 1 to 5 of [the plan](wp8.02-the-alternative-measured.md) are ticked; item 5, the
compaction checkpoint, hands back `DONE`. Item 6, the measured runs, is next, a `RUN`.

**Done.**

- `a800b89 docs: tick WP8.02 item 1, the fixture solved again`
- `01323e0 feat: the map's renderer seam, furniture and gestures (WP8.02 item 2)`, `6a6621a` its tick
- `405792d feat: the canvas route and its raster worker (WP8.02 item 3)`, `6a2f5c0` its tick
- `bfcef67 feat: the vtk route (WP8.02 item 4)`, `4ee960e` its tick
- `37e01f7 docs: tick WP8.02 item 5, the compaction checkpoint`
- This note.

**Measured.**

- The plan, before this step: 1 session, 2 sub-agents, 0.6 agent hours, 4 touches; claude-fable-5-2 0.09 M out,
  6 M cached, claude-opus-5-5 0.03 M out, 4 M cached.
- The fixture's walk: 2,143 s; `trial`'s solve 1,941 s at 109,694 triangles.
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
  `NANOPNP_KIT_OUT`, and the next helper copies it into `docs/design/trial/results/`.

**Open.** None.

**Next.** Set item 6's task `in_progress` and hand back this `RUN`, from `/home/user/nanopnp`, one command:

```bash
mkdir -p .git/wp8.02-results && NANOPNP_KIT_OUT=/home/user/nanopnp/.git/wp8.02-results NANOPNP_KIT_ROUTE=canvas NANOPNP_MACHINE=container-canvas .claude/scripts/gui/kit.sh spikes/wp8.02 8822 > .git/wp8.02-kit-canvas.log 2>&1; NANOPNP_KIT_OUT=/home/user/nanopnp/.git/wp8.02-results NANOPNP_KIT_ROUTE=vtk NANOPNP_KIT_ROUTES= NANOPNP_MACHINE=container-vtk .claude/scripts/gui/kit.sh spikes/wp8.02 8822 > .git/wp8.02-kit-vtk.log 2>&1; echo "exit $?" >> .git/wp8.02-kit-vtk.log
```

It takes about 30 minutes: WP8.01's run took 15 on three routes, and C1 and C2 now run on five. When the prompt
names the logs, copy `.git/wp8.02-results/container-canvas.json` and `container-vtk.json` into
`docs/design/trial/results/`, read each mark's line at the end of both logs, and tick item 6 with an Outcome
that gives C1 and C2 by route, the drag and the zoom apart, and every other mark on `canvas` and `vtk`.
