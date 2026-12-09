# WP8.07 hand-off

## Step

implement, items 1 to 7 done and ticked; item 8 is next.

## Done

- `e0ea0c6` feat: Continuum's side and front end, the grips' rebuild after a pause (item 6)
- `7f24475` docs: tick WP8.07 item 6
- The commit of this note ticks item 7, the compaction checkpoint.
- Items 1 to 5 and their ticks landed at `025ba7b`.

## Measured

- `tests/tier1/test_gui_continuum_side.py`: 9 tests, 5 s. `test_gui_plugins.py`, `test_gui_viewmodels.py`,
  `test_gui_physics_side.py`, `test_gui_scenes.py` with `-n 4`: 23 tests, 10 s.
- `render_workbench.py --kit <r> --states .claude/scripts/gui/continuum.states.json --only k1 --shots <r>/shots`:
  K1 axe-core, 0 of 6 runs with a violation; the Region and Mesh shots read, light.
- Charged tube, mesh by SICN: bars 0.7 to 0.8, 0.8 to 0.9, 0.9 to 1.0 hold 6, 67 and 974 elements; least SICN
  0.7246, least gamma 0.6342.

## Decided

- The names item 6 gave are in the plan's Outcome under *The side*. The map's writes send its context `tool` as
  well, so `marks`, `pick`, `handle`, `probe` and `clear` take `tool`; the side's held probes are `probes`.
- `handle_value` refuses a grip value of 0 nm or less (`Value > 0.`, `case_paths` the grip's path): no schema
  bound refuses a reservoir radius or a membrane thickness of 0 or below at `set_value`.
- *Built over*, held where the model draws its own pore, says "Not used: the model draws its own pore."; the
  status note keeps `ContinuumModel.status()`'s sentence.
- `.claude/scripts/gui/continuum.states.json` is a first draft for item 9: servers `charged-tube` and `keys`,
  states `region`, `mesh`, `exposed`, a dock, and keys with an empty walk. Item 9 adds the plan's other states,
  the keys' walk and the measures (`physics.states.json` is the pattern).
- The glossary's SICN and gamma are left to item 10, which lists them.

## Open

None.

## Next

Start item 8 of `docs/plans/phase-8/wp8.07-continuum.md`, VER-105's test: read the clause
(`uv run .claude/scripts/clause.py VER-105`), `tests/tier1/gui_physics.py` (`served`) and
`tests/tier1/test_gui_physics.py`, then write `tests/tier1/gui_continuum.py` and
`tests/tier1/test_gui_continuum.py`. Browser tests need `uv run just web` first, and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1` in the
environment. A script that builds spawns a child: put its body under `if __name__ == "__main__":`. First command:
`git log --oneline -6`.
