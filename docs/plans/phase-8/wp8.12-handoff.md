# WP8.12 hand-off, item 19: the round-2 verdicts collected, two questions to the author

- **Step:** Implement, item 19 (the author's round-2 verdicts), `.claude/skills/np-gui/collect.md` step 3, waiting
  on the author's two answers. The ship (`np-ship/wp.md` §4 steps 3 to 5: this note deleted, the records brought to
  their merged state, `docs: WP8.12 review recorded`) follows item 19. PR #876 is open; CI ran at `beb35fa` after the
  VER-103 fix.
- **Done:** The commit `docs: WP8.12 hand-off, item 19's verdicts collected` holds the review record
  `docs/design/reviews/2026-12-16-analysis.md` (13 cards, all marked; each note and pin disposed), REV-8.12-4 gaining
  the author's three pins and the difference's extent, REV-8.12-7 new (a material system in its own package, the
  author's), and `docs/plans/phase-8/current.md`. Item 19 is not ticked.
- **Measured:** On the render's shown run (`7b8460e`'s `solved`, run `charged-tube/0fd529ddf956`), the potential at
  r = 0, z = 1 nm is 12.537 mV and at r = 0.5 nm, z = 1 nm 12.488 mV (`post.fields.field_at`). The run's
  `wall_extent_nm` is (5.0, 3.0), so `pore_window` is (0, 12.5, −13, 13) nm.
- **Decided:** Ten cards `keep`, three `change`. The empty band left of r = 0 (`tiles`, `wide`) and the difference
  stopping at r = 12.5 nm (`two-runs`) share one cause, `views:map`'s `fit` centring `window_nm` in a wider plot, and
  are REV-8.12-4's first point. The materials note is REV-8.12-7, not built here.
- **Open:** The two questions handed back, verbatim as the `ASK`'s JSON: "Which icon should stand for a map plot
  group in the tree of results?" and "When should the maps stop giving room to the empty side of the axis?"
- **Next:** With the answers, build or file each, then tick item 19:
  1. The icon: edit `web/src/frame/icons.tsx` (`TREE_ICONS.map`; for the banded or coloured square, an SVG string in
     Lucide's 24 px, 2 px stroke style beside the imports, with its licence comment), run `uv run just web`, and run
     `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_frame.py tests/tier1/test_gui_analysis.py`. Re-shoot
     `frame-map-light` (`render_workbench.py --kit <out> --states .claude/scripts/gui/analysis.states.json --only k1
     --shots <out>/shots`) and inspect the tree's rows. If the coloured square is chosen, amend WB-22 in
     `docs/design/workbench.md` (one icon set, monochrome) in the same commit.
  2. The band: if the answer is WP8.12, fix `fit` in `web/plugins/views/map/view.ts` to start a map whose window has
     r ≥ 0 at its left edge, and widen `scenes.difference`'s grid to the framed plot's reach; keep VER-103 (c), whose
     earlier trial broke (REV-8.12-4); run `tests/tier1/test_gui_views_map.py` and `test_gui_analysis.py` with
     `NANOPNP_REQUIRE_BROWSER=1`; set REV-8.12-4's first point fixed. Otherwise set REV-8.12-4's ruling to the
     package chosen.
  3. Add the answers and what was built to the record's *What is put to the author* and the `layout` and `tiles`
     rows, tick item 19 with its Outcome, and hand back for the ship.
