# WP8.27 hand-off

**Step.** Implement: items 1 to 6 built and ticked, with the checkpoint (item 6); next is item 7 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), the host and the shared views.

**Done.**

- `deb0200e` feat: Physics' clicks, names, ranges, tab state and unverified terms on the server (WP8.27 item 5).
- `2c042647` docs: tick WP8.27 item 5.
- `9dbae3ca` docs: tick WP8.27 item 6, the checkpoint.

**Measured.**

- `tests/tier1/gui`, `tests/tier1/api`, `tests/tier1/io` and the static VER-88, VER-61 and VER-45 files under
  `-n 4 --dist loadfile -m "not ci"` with `NANOPNP_REQUIRE_BROWSER=1`: 668 passed in 166 s.

**Decided.**

- `plane.SOLID_PICK` is `solid:`. Only `_conditions_plane` gives domains `pick` and `picked`; `scenes._plane_layer`
  takes `pick` before `domain`. `PhysicsSide.pick` answers `{item, field}` or None; `_pick` keeps `solid:<name>`
  only where the name is in `model.solids()`, so a click on the electrolyte picks none. The boundary
  `membrane_outer` answers none. On `charged-tube`, cis is grounded and the wall is no idealised pore's.
- `PhysicsSide` holds `shown_in`, `picked` and `meshed` by `(context.tab, root, name)`; `look(context, model)`.
  `app.TAB_HEADER` is `X-Nanopnp-Tab`, cut to 64 characters; `Context.tab` defaults to "".
- `ExposedValue.span`, new, is the range as the file writes it (an open end None). `Exposing` keeps no state, and
  `served.UNITS` is gone (`io.variables.unit_symbol`). An open end's box shows no value; its hint is the
  schema bound, else "no limit set". A range that is `[null, null]`, out of order, or not two items is refused.
- `PhysicsModel.status()` returns None where the study names the model, and the form then has no `status` note.
- The *Variable names* scene has the columns Name, Library name, Field and Unit. A vector's cells are
  `<name>_r, <name>_z`. Where nothing resolves, its one note is "The shown study cannot run with the model." plus
  the problem's words.
- `scenes.equations(..., unverified=)` is keyed by `Written.term.name`. It lists the declared host and joined
  parts whose kernel term has a display and no `verified_by`. Hidden terms in force with no case go under the
  list *Terms not verified*, read only where the model builds.
- The history test's held range end is now the VER-111 (a) edit "range written at one end".

**Open.** None.

**Next.** The main session lands these commits. The next helper, on Opus 5.5 at high, reads the plan's item 7
details and D8, D11, D13 and D14. It starts at `web/src/platform/server.ts` (send `X-Nanopnp-Tab` with every read and
write), then `web/src/frame/Form.tsx`. It checks with `uv run just web`, then
`NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n 4 --dist load tests/gui/views/test_gui_views_map.py
tests/gui/views/test_gui_views_others.py`. Item 7 also adds these types to the front end's type files:
`muted` on series, `folds`/`folded` on sections, `unverified` on equation blocks, a pick's `{item, field}` answer
and `Context.tab`. Items 7 and 8 must update the browser tests that name old ids:
`tests/gui/suites/test_gui_continuum.py` lines 462 (`parts-boundaries` is now `parts`) and 486 (the bands' rows'
ids now carry the measure). VER-104 (f) in `tests/gui/suites/test_gui_physics.py` (about line 375) cycles picks
by `]`, which now reach `solid:<name>` domains. Item 10 must update the state `band:0.7,0.8` and `parts-boundaries`
in `.claude/scripts/gui/continuum.states.json` (lines 309 and 562). Item 11 must fix `docs/guide/workbench.md`
line 155, which still lists "a range typed at one end" among held values.
