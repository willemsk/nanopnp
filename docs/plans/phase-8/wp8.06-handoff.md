# WP8.06 hand-off

## Step

implement, item 9: the measures are done and committed, every mark but K4 met; K4's walk is handed to
`np-reviewer`. Item 9 stays unticked until the walk's reply is read.

## Done

- `c937f2a` feat: measure Physics, and keep a focused field in view (WP8.06 item 9)
- this commit: docs: WP8.06 hand-off, item 9's walk

## Measured

- K1 0 of 22 runs failing; K2 0 of 44; K3 20 of 20 actions in each theme, the six regions in 31 Tabs and 31
  Shift+Tabs; K11 met (3 tabs wired, 1 separator, 50 to 58 by the arrows); no page error.
- C1 1042.9, 400.3, 404, 381.8, 363.8 ms over 109,694 triangles; C2 median 30.4 ms, p95 46.9 ms over 94 steps.
- First run's misses, now fixed: K2 24 of 44; K3 18 of 20; C1 and C2 not drawn.
- `test_gui_physics.py`, `test_gui_frame.py`, `test_gui_physics_side.py`, `test_gui_viewmodels.py`, `-n 4`:
  35 passed in 59 s.

## Decided

- C3 is recorded from VER-104's (e), whose oracle is the plan's C3 on the plot's table; no `exact.py` run.
- The plan's "one dark" is each state's dark run (the kit measures both themes); "one at 2560" is the state
  `conditions-2560`.
- The measures' outputs are under `.git/wp8.06/`: `kit.json`, `frames.json`, the 22 shots in `kit/shots/`
  (`frame-<state>-<light|dark>.png`). Not committed; item 10's digest may take its *after* from them.
- Seen, left to the digest's verdicts (item 11), not faults of the move: a choice lists a model's id as its label
  (`pnp-ns`), as today's pane does; a section's title is repeated as its table's (*Solid permittivities*,
  *Boundaries*, *Exposed values*); the exposed table's Name box clips a long name in a 270 px pane; the mesh
  map's legend names materials in lower case, the region map's capitalised.

## Open

None.

## Next

The main session starts `np-reviewer` on K4's walk (this hand-back's `WORKER`). The helper after it reads the
walk's reply; sets `marks.K4` in `docs/design/audit/wp8.06.json` from `docs/design/audit/wp8.06-criteria.md`
(drop `pending`); measures again any mark a fix of the walk touched, with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium
NANOPNP_REQUIRE_BROWSER=1 uv run python .claude/scripts/gui/render_workbench.py --kit .git/wp8.06/kit --states
.claude/scripts/gui/physics.states.json --only <marks> --json`; adds K4 to item 9's Outcome in
`docs/plans/phase-8/wp8.06-physics.md`; ticks item 9 in its own commit; then item 10. A fail the walk leaves open
is put to the author (`ASK`) before the tick.
