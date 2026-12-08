# WP8.05 hand-off

## Step

Implement, item 8: the measures are done and committed, every mark but K4 met; K4's walk is handed to `np-reviewer`.

## Done

- `31ce287` feat: measure the shared views, and pan a slow map by its last frame (WP8.05 item 8)
- This note's commit, `docs: WP8.05 hand-off, item 8's walk`.

## Measured

- The fixture: fetched, not solved, in 90 s; its run 109,694 cells, the map 438,776 linear triangles.
- K1 0 of 24 runs failing; K2 0 of 48; K3 19 of 19 actions in each theme, the regions in 18 Tabs and 20 Shift+Tabs;
  K11 met; P1 and P3 met; no page error.
- C1 1012 to 1589 ms over five pages; C2 median 29.7 ms, p95 47.2 ms (before the fix 110.4 and 140.9); K7 median
  96.8 ms, p95 127.5 ms, none lost; P2 29.9 and 30.7 ms, none missed.
- C3: 20 probes, 3 cuts of 400 points, each table of 400 rows: relative difference 0, every text equal.
- A key's pan, which draws the map in full: median 87 ms, the most 105 ms over 20 (SwiftShader).
- The four clips: 49, 41, 31 and 38 frames, 0.1 to 2.2 MB each, in 48 s.

## Decided

- C2 is met by moving the last drawing by CSS while a pointer pans or zooms a map whose full frame takes over
  34 ms; the map is drawn in full 150 ms after the gesture rests. On a fast renderer every frame is drawn in full.
  The ship's review should judge whether this meets C2's "pan and zoom hold 100 ms a frame"; the record says how
  it passes.
- The measures' outputs are under `.git/wp8.05/`: `kit.json`, `frames.json`, `exact.json`, `c3.json`,
  `points.json`, the kit's 24 shots in `kit/shots/`, the clips in `clips/`. They are not committed; item 9 takes
  the digest's pictures from them or shoots them again (`clips.py`, `render_workbench.py --kit … --shots`).
- The probe's clip runs before the vertex's: the gallery's `clear` keeps the outline's vertices.

## Open

None.

## Next

The main session starts `np-reviewer` on K4's walk (this hand-back's `WORKER`). The helper after it reads the
walk's reply, sets `marks.K4` in `docs/design/audit/wp8.05.json` from `docs/design/audit/wp8.05-criteria.md`,
measures again any mark a fix of the walk touched (`render_workbench.py --kit .git/wp8.05/kit --states
.claude/scripts/gui/gallery/views.states.json --only <marks>`, with `NODE_PATH=$(npm root -g)` and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`), ticks item 8 and commits; then item 9.
A fail the walk leaves open is put to the author (`ASK`) before the tick.
