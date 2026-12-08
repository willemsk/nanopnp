# WP8.06 hand-off

## Step

implement: items 1 to 8 are done and ticked; item 9 is next. This hand-back is item 9's compaction checkpoint:
the next helper starts fresh, at item 9's measures.

## Done

- `49d7473` test: VER-104's browser test, and the equations set by the host's KaTeX (WP8.06 item 8)
- this commit: docs: WP8.06 hand-off, implement item 8

## Measured

- `tests/tier1/test_gui_physics.py`, with the browser: 11 passed in 30 s, alone.
- `test_gui_views_map.py`, `test_gui_views_others.py`, `test_gui_physics_side.py` and `test_gui_physics.py`
  together, `-n 4 --dist loadfile`: 30 passed in 36 s.

## Decided

- The plan's item 8 Outcome holds what the test found and fixed, and what it does where the form cannot.
- `.claude/scripts/gui/physics.states.json` does not exist yet: item 9 writes it, as the plan's *The measures
  and the digest* lists its states.
- `current.md` of Phase 8 still says the plan waits for its merge; the finish updates it.

## Open

None.

## Next

Item 9 of `docs/plans/phase-8/wp8.06-physics.md`: read `.claude/skills/np-implement/finish.md`, *The
compaction checkpoint*, whose step 1 this hand-back took; then write `.claude/scripts/gui/physics.states.json`
after `frame.states.json` with the states the plan's *The measures and the digest* names, and measure K1 to
K3 and K11 with `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states
.claude/scripts/gui/physics.states.json`, as `docs/design/audit/wp8.05-criteria.md` records its run, the
browser variables `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium NANOPNP_REQUIRE_BROWSER=1`.
