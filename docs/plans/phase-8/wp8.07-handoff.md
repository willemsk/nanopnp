# WP8.07 hand-off

## Step

implement, items 1 to 5 done and ticked; item 6 is next.

## Done

- `b553db8` refactor: Continuum's logic in its model, the region's preview and grips (item 5)
- `f07f23b` docs: tick WP8.07 item 5
- Items 1 to 4 and their ticks landed at `7e18fb1`.

## Measured

- `states.boot("charged-tube")`'s continuum model: Region's grips `thickness:cis` at z = 1.4 over r = 5.2 to 30 nm,
  `thickness:trans` at −1.4 over 3.8 to 30, `reservoir` at r = 30 over z = ±1.4. *Build region* after a thickness
  change, through the queue: `progress()` gives (2, 2, "Region", a start), built in 0.7 s.
- `tests/tier1/test_gui_screens.py -k 'meso or continuum or c-region or c-mesh or tool_change or test_ver78_o' -n 4`:
  23 tests, 69 s. `test_gui_viewmodels.py`: 3 tests, 7 s. The land runs the rest of `test_gui_screens.py`.

## Decided

- The names item 5 gave are in the plan's Outcome under *The logic*. In short: `ContinuumModel.own_outline()` is
  the plan's `supplied()`; `own_walk`, `status`, `build_held`, `unbuilt(tool)`, `held(path)`, `domains`, `used`,
  `scale`, `part_sizes`, `built_table`, `next_table`, `built_wall_nm`, `gate()` -> `(sicn, gamma, floor) | None`,
  `readout(tool)` -> `[(name, value, unit | None)]`. The constants (`PART_ROWS`, `DOMAIN_FIELDS`, `SUPPLIED`,
  `TOOL_STAGES`, `IDEALISED_*`, `OUTLINE_*`, `GLOBAL`, `WALL`, `PORE_RADIUS`, `EDIT_HELD`) live in `continuum.py`.
- `builds.py`: `BUILDS`, `STAGE_TITLES`, `STATES`, `NO_CASE`, `covering(tools, running)`,
  `tool_states(model, tools, states=None) -> {tool: (row_state, word)}`; `BuiltModel.progress()`, `unbuilt`,
  `build_held`; `_resolved` and `_selected(upto)` key `resolve` once a read. `tools.py`'s `refresh_pane` reads
  `tool_states`; the pane's `unbuilt` and `covering` methods are gone.
- `plane.py`: `plane(…, labels=True)`; `region_preview(model) -> Plane`, with the note `UNBUILT_PREVIEW`;
  `region_handles(model) -> tuple[Handle, ...]`, `Handle(id, label, axis, at_nm, span_nm, path)`, the side
  writing each mark's `text` with `context.look.text`; `handle_value(model, id, at_nm) -> (path, value)`, which
  raises `UnknownNameError` for a grip the model lacks.

## Open

None.

## Next

Start item 6 of `docs/plans/phase-8/wp8.07-continuum.md` (*The side*). Read
`src/nanopnp/gui/workbench/suites/continuum.py` and `suites/physics.py` (the pattern: `PhysicsSide`, its reads,
writes and form), `src/nanopnp/gui/workbench/opened.py` (`pump`), `web/plugins/physics/` (`plugin.json`,
`index.ts`) and `tests/tier1/test_gui_physics_side.py` (the `booted` fixture) before writing
`tests/tier1/test_gui_continuum_side.py`. The browser tests need `uv run just web` first, and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1` in the
environment. A script that builds spawns a child: put its body under `if __name__ == "__main__":`. First command:
`git log --oneline -6`.
