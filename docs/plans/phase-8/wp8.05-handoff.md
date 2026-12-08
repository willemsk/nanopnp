# WP8.05 hand-off

## Step

Implement: the lanes joined, items 2 to 7 done and ticked; item 8 is next.

## Done

- `0b05da2` feat: the shared map drawn, its layers, bars and furniture (WP8.05 item 2)
- `2b4eb49` feat: the shared map's actions, its marks, the cut's drag and its form (WP8.05 item 3)
- `4f5a924` feat: the plot view, its table and the cut it follows (WP8.05 item 4)
- `688a161` feat: the molecule and the equations views (WP8.05 item 5)
- `1a2067b` docs: the guide's shared views, and the example's plot (WP8.05 item 6)
- This note's commit, `docs: join lanes A and B (WP8.05 item 7)`: `tests/tier1/test_gui_views_linked.py`, the
  `palette`, `low` and `high` contract in `web/src/scenes.d.ts` and `docs/guide/plugins.md`, the ticks, the
  lanes' Outcome in the plan, and this note.

## Measured

- The lanes' estimates (D12): serial 762 minutes, lanes 551. The lanes' own test runs: lane A's
  `test_gui_views_map.py` 7 tests in 33 s; lane B's three files 20 tests in 30 s.
- The five view files together on the joined tree (`test_gui_views_map.py`, `_others.py`, `_linked.py`,
  `test_gui_plugins.py`, `test_gui_scenes.py`): 28 passed in 72 s; `test_gui_views_linked.py` alone 20 s.
- The join: no conflict in the cherry-picks.

## Decided

- The lanes' base was `69b0e76c`; the main session's prompt named `69b0e765…`, which is no object, and both
  workers reset to `69b0e76c`.
- The linked test reads the run's fields only after the plot's first read: the gallery writes the fields file
  at its first read of a field.
- The lanes' records stand in the plan's second Outcome; the example's changelog line is item 9's.

## Open

None.

## Next

Item 8 of `docs/plans/phase-8/wp8.05-the-shared-views.md`: skip the compaction checkpoint (`helper.md`), then
start the measures with the fixture: `.claude/scripts/gui/fixture.sh` fetches or solves 2WCD's `trial` run into
`<git common dir>/wp8.01/fixture`, absent on this host; a solve takes 36 minutes, so hand back `RUN` for it.
Then write `.claude/scripts/gui/gallery/views.states.json` and `clips.py` and make `kit.cjs`, `frames.cjs` and
`exact.py check` read it (the plan's *The measures*); run the browser tests with
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` after `uv run just web`.
