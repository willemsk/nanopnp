# WP8.07 hand-off

## Step

implement, items 1 to 8 done and ticked; item 9 is next.

## Done

- `bbc4ab8` test: VER-105's browser test of Continuum (item 8)
- `0aada6a` docs: tick WP8.07 item 8
- Items 1 to 7 landed at `6422bf6`, with `b5c3610`, the side test's wait for the grips' rebuild.

## Measured

- `tests/tier1/test_gui_continuum.py`: 11 tests, 41 s alone and 41 s under `-n 3 --dist loadfile`.
- `tests/tier1/test_gui_views_map.py`: 9 tests, 25 s, after the map's change. `test_gui_continuum_side.py`: 9 tests, 4 s.

## Decided

- The item-8 Outcome in the plan names the three fixes the test found: the Mesh probe's value follows the
  colouring, the map's test hook gives `outlined`, and `bringIn` frames a grip with a 24 px margin
  (`BRING_MARGIN_PX` in `web/plugins/views/map/view.ts`).
- VER-105 (g)'s 10⁻¹² holds on the probe's value, SICN with the elements by material and gamma with them by gamma,
  against a third route from the element's corners; the probe's text, at three decimals, is held equal to that route
  printed alike.
- The default Region view frames the pore (about 93 px/nm on the charged tube): r = 30 nm is out of view until a
  grip's choice or a pick's cycle brings the window in. Item 9's states that drag the reservoir's grip choose it by
  `]` first.

## Open

None.

## Next

Start item 9 of `docs/plans/phase-8/wp8.07-continuum.md`: read its *Implementation details* paragraph *The measures
and the digest*, then `.claude/scripts/gui/physics.states.json` as the pattern, and extend
`.claude/scripts/gui/continuum.states.json` with the plan's other states, the keys' walk and the measures. Build the
front end first (`uv run just web`), with
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1` in the
environment. K4's walk goes to `np-reviewer` (hand back `WORKER`). First command: `git log --oneline -4`.
