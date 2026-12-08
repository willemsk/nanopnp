# WP8.06 hand-off

## Step

implement, after the join: items 1 to 7 are done and ticked; item 8 is next.

## Done

- `01fb20f` feat: the served form drawn, and the host's mathematics (WP8.06 item 2), lane A
- `c125128` feat: a suite's tools in the tree, their views, links to a field and Lucide's icons (WP8.06 item 3), lane A
- `cb96d18` refactor: Physics' logic moved out of the pane, the plane's four (WP8.06 item 4), lane B
- `06fc5ad` feat: the scenes' additions and the table view (WP8.06 item 6), lane B
- `eb05f2b` feat: Physics' side and its front end (WP8.06 item 5), lane B
- this commit: docs: join lanes A and B (WP8.06 item 7)

## Measured

- The joined tree, with the browser (`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium NANOPNP_REQUIRE_BROWSER=1`):
  `test_gui_frame`, `test_gui_plugins`, `test_gui_physics_side`, `test_gui_scenes`, `test_gui_views_map`,
  `test_gui_views_others`, `test_gui_viewmodels`, `test_gui_workbench` and `test_physics_model`, 54 passed in
  66 s with `-n 4 --dist loadfile`; `test_gui_screens.py`, 153 passed in 195 s with `-n 4`.
- The lanes' build times were not reported by the workers.

## Decided

- The lanes' records are in the plan's *Outcome — the lanes, items 2 to 7*; item 10's changelog writes from it.
- The join added `FormNote.terms` (`Note.terms` in `workbench-api.d.ts` and the example's copy); `Sentence` in
  `web/src/frame/Math.tsx` takes `terms` and marks them in a sentence's words; Physics' composer note gives
  `terms=["later-phase"]`. It closes lane B's record that the note could not carry the plan's term.
- `test_gui_plugins.py`'s VER-101 test lists `physics` among the own plugins.
- Run together, the lanes' test files take over 4 minutes: split `test_gui_screens.py` from the rest.

## Open

None.

## Next

Item 8 of `docs/plans/phase-8/wp8.06-physics.md`: read VER-104 (`uv run .claude/scripts/clause.py VER-104`) and
the plan's *Verification* row for `tests/tier1/test_gui_physics.py`, write that test with its helper
`tests/tier1/gui_physics.py:served` on `gui_views.py:serve`, move `web/plugins/views/equations/` to
`workbench.math` and drop the plugin's own KaTeX copy, then run `uv run just web` and
`uv run pytest tests/tier1/test_gui_physics.py tests/tier1/test_gui_views_others.py` with the browser variables
above.
