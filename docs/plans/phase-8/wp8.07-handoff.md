# WP8.07 hand-off

## Step

implement, done: every item ticked, the records delivered, PR #810 opened (base `main`, head
`claude/clever-franklin-pfsb1i`). Next is the ship.

## Done

- `19ef561` fix: a blocked build in the workbench's own words (WP8.07 item 11)
- `8807d3f` docs: tick WP8.07 item 11
- `0a9f710` docs: WP8.07 delivered: both plans' status and the stream's position
- this note, `docs: WP8.07 hand-off, implement done`

## Measured

- K1 0 of 22 runs failing, K2 0 of 44, K3 17 of 17 per theme (Tab 34, Shift+Tab 33), K11 met, no page error: over
  `continuum.states.json` after `46ce8cd` and `19ef561` (`render_workbench.py --kit … --only k1,k2,k3,k11`).
- P2 median 30.9 ms, p95 31.5 ms, 0 missed (`--frames … --marks p2`).
- 194 tests passed in 76 s over the touched files, `NANOPNP_REQUIRE_BROWSER=1`,
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`; none skipped.
- `region-blocked` shot: K1 0 of 2 runs failing.

## Decided

- The author's answer on `blocked`: "Plain title and remedy, written by the workbench (Recommended)", recorded as
  RUL-8.07-3 and WB-89; VER-105 gains (j).
- The gate errors carry `criterion` and `numbers` (`NanopnpError`, `Refusal`), set at stages 5 and 6; the region's
  reservoir check now names `geometry.reservoir.radius_nm`. Stage 4's checks keep the library's message under "The
  build of the <stage> stopped", left for WP8.09's Meso.
- Today's workbench (`gui/web/tools.py`) keeps its "blocked by" title until WP8.13.
- The browser tests need `NANOPNP_CHROMIUM` above here: Playwright's Python wants headless shell 1255, the image
  holds 1243.

## Open

None.

## Next

The ship: `/np-ship wp 8.07` on PR #810, on Sonnet 5.5 at medium effort, from `.claude/skills/np-ship/SKILL.md`.
First command: `git log --oneline -5`.
