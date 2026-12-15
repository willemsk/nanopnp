# WP8.12 hand-off, item 12's measures

- **Step:** Implement, item 12. Every mark but K4 is measured and met in `docs/design/audit/wp8.12.json`. K4's walk
  goes to `np-reviewer` (hand-back `WORKER`), and item 12 stays unticked until it is recorded. Opus 5.5 at high.
- **Done:**
  - `52616e6` chore: Analysis's measures in the kit (WP8.12 item 12)
  - this note's commit, with `docs/design/audit/wp8.12.json`
- **Measured:** All at `52616e6`, 1440 x 900, Chromium 158.0.8127.88 on SwiftShader, no page error. The note's numbers
  repeat `wp8.12.json`'s.
  - K1: 24 runs, 0 failing. K2: 48 runs, 0 failing. Both over 12 states, taking 1 min 46 s.
  - K3: 14 of 14 actions in each theme. The Tab walk takes 40 or 42 presses forward and 41 back.
  - K11: met. P3: built once, one canvas, 7 frames hidden and 9 shown, no new WebGL context.
  - C1: 272 to 304 ms over 5 pages for 4,188 triangles. C2: p95 48.1 ms over 94 steps.
  - C3: a maximum relative difference of 0 over 22 probes, the 400-point axial line, 110 values in *Probes* and 36 in
    *Cut values*, with every text equal. *Quantities* has 5 rows, all equal.
- **Decided:**
  - `analysis.states.json` is rewritten for what was built. It uses one server, `{"project": "solved"}`, which
    `solved.py` builds in place for each run (about 10 s). It is not copied, because the store's records and the
    sweep's plan name their folders by absolute path. The project outlives the server so that `exact.py analysis`
    can read it.
  - C3's route is `kit.cjs:analysisC3` with `exact.py analysis`. The check uses `field_at` for the map and *Probes*,
    `axial_cutline` for the line, the lowest and highest of `axial_cutline` or `radial_cutline` for *Cut values*,
    and `qoi_rows` of the record for *Quantities*. P3 uses `kit.cjs:revolvedP3`, where the canvas is marked and found
    marked again.
  - C1 is reported on the charged tube's 4,188 triangles. The 100,000-triangle line remains the shared views' (WP8.05,
    WP8.21), and the `about` text says so.
  - Seen on the shots and noted for item 13's digest, with no mark missed: *Cut values* gives the potential's lowest
    along the axis as `2.929e-17` mV, which is the library's rounding noise at the bath's 0 mV.
- **Open:** None.
- **Next:** Once K4's walk returns, a fresh helper adds `marks.K4` to `docs/design/audit/wp8.12.json` (shaped like
  `wp8.10.json`'s: counts by level, `failing`, `faults_fixed`, `walk`) and appends the walk to `about`. It then
  ticks item 12 in `docs/plans/phase-8/wp8.12-the-tree-of-results.md` in its own commit and starts item 13. If the
  walk fixed code, the helper first reruns the K1 and K2 states the fix touches:
  `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states .claude/scripts/gui/analysis.states.json --only k1,k2 --state-ids <ids> --json`.
  It also runs `npm ci` in `.claude/scripts/gui/` and `uv run just web` first.
