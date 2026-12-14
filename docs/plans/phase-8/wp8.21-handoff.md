# WP8.21 hand-off

**Step:** implement, at the compaction checkpoint. Items 1 to 11 are ticked; the checkpoint awaits its land. No
package pull request is open yet: the finish writes it.

**Done:**
- `docs: WP8.21 hand-off, item 11 checkpoint` ticks item 11 and writes this note, on top of `1d85f620` (the join's
  land, `e05ad2b0` and its follow-ups).

**Measured:**
- The fast static Tier 1 checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`) on the joined tree:
  38 passed in 37 s.
- The join's figures (136 browser tests in 141 s; VER-107 (f) and VER-106 (m) in 435 s; lanes A and B 27 and 61
  minutes against D12's 780 serial) stand in item 10's Outcome and are not repeated.

**Decided:**
- Lane B's item 9 choice, the document's own `camera` node counted as framing, stands as accepted at the join; the
  review may still revert it. Meso's VER-107 (f) fix lives in the test helper `_click_a_residue`, which takes a
  predicate and clicks past a pick with no row in the residues table.

**Open:** none.

**Next:** item 12 of `docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md`, the measures (D11): read D11 and
item 12's row, then build `views.states.json` and `exact.py` and hand back `RUN` for K4's walk, following
`.claude/skills/np-implement/wp.md`. Its done-criterion is `docs/design/audit/wp8.21.json` holding the measures and
`tests/tier1/test_gui_views_linked.py` passing under `NANOPNP_REQUIRE_BROWSER=1` after `uv run just web`. Model:
Opus 5.5 at high effort (the build role).
