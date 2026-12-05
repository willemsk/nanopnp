# WP8.01 hand-off

## Step

Implement, item 9: the Colab run (D8). `colab_t4.py` and `colab.sh` are written and committed; the static build
is frozen at `spikes/wp8.01/host/static/` (ignored, 19 MB, 6.6 MB packed). This helper hands back a `RUN` of
`colab.sh`. Item 9 is not ticked.

## Done

- `docs: WP8.01 hand-off, implement item 9 run`: `.claude/scripts/gui/colab_t4.py`, `.claude/scripts/gui/colab.sh`
  and this note.

## Measured

- The freeze: `server.py --freeze <git common dir>/wp8.01/freeze` under `frames.cjs --marks c1,c2,p2 --pages 1`
  wrote six answers (`tree`, `plugins`, `mesh`, `raster`, `outline`, `contour` of `trial`); `npm run static --`
  that folder built the page with the five plugins. Served by `python3 -m http.server`, `frames.cjs --marks
  c1,p2 --pages 1` ran on it with no missing file: C1 481 ms `heatmap`, 467 ms `contour`, 4,080 ms `mesh3d`; P2
  46.4 ms median, 60.4 ms p95 (SwiftShader, a harness check, not a measure).
- `NANOPNP_COLAB_DRY=1 colab.sh spikes/wp8.01/host/static`, exit 0: the wheel's sha256 checked, the CLI
  installed into `<git common dir>/colab/`, `colab usage` 600.00 units, 0.00/hr, 0 assignments; 3 parts.

## Decided

- Deviations from the plan's *Grounding* and item 9, for item 9's Outcome:
  - `colab run` takes one script and uploads no file, so `colab.sh` uses the session's commands in its place:
    `colab --auth adc new --gpu T4`, `upload` of the build in 3 MB parts, `exec -f colab_t4.py --timeout 900`,
    `download t4.json`, `stop` on any exit. `exec` gets no `--env`: its prelude would precede
    `from __future__`; `args.json` in the archive carries the arguments.
  - The driver is 580 (the main session's probe: Tesla T4, 580.82.07), not the guide's 525: `colab_t4.py`
    installs `libnvidia-gl-<major>` of the driver `nvidia-smi` reports, `-server` where that fails, and records
    `vulkaninfo --summary` without gating on it.
  - The secret: `colab.sh` writes only its first JSON object (`raw_decode`), so a trailing `%` is dropped.
  - The wheel's full sha256: `ea7cb8a6a2ec33ac02394dc7be8acd11ca1f31444e1fa529813e8298a1d0b29e` (PyPI's JSON).
  - `NANOPNP_CHROMIUM` is the absolute path `shutil.which` gives; Node 22 by `n` only where the VM's is older.
- In this session's SwiftShader, `heatmap`'s C2 wheel steps measured 46.6 ms median, 47.4 ms p95 (37 steps,
  harness check): no slow steps this time, unlike item 8's second run. Item 11's report may name it.

## Open

None.

## Next

Read the `RUN`'s log, whose path the prompt gives, and `docs/design/trial/results/t4.json`. If `failed_at` is
null and `renderer` holds `NVIDIA`, write item 9's Outcome in `docs/plans/phase-8/wp8.01-the-kits-trial.md` (C1,
C2 per route, P2, the renderer, the driver and GL package, the units used from the two `colab usage` lines, the
deviations above) and tick it. If it failed, fix a fault of the scripts and hand back a `RUN` again once; a
refused login, quota or driver ends item 9 as D8 says, its Outcome naming the step. Commit the results file
with the Outcome. Then item 10: hand back a `WORKER` of `np-reviewer` for `docs/design/trial/criteria.md`.
