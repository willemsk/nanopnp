# WP7.09 hand-off

## Step

Implement, at item 9: items 1 to 8 are done and ticked; item 8, the compaction checkpoint, ends this helper.

## Done

- `28945e9` `test: log REV-257's force on 2wcd-shell's walk (WP7.09 item 7)`.
- `fe74f2d` `test: VER-59's stage-ten key at algorithm revision 2 (WP7.09 item 6)`, the land's fix.
- `77cb270` `test: VER-62's walks re-recorded for the blend and the density continuity (WP7.09 item 7)`, with
  item 7's Outcome in the plan.
- `143cf00` `docs: tick WP7.09 item 7, the walks`.
- This commit: item 8's tick and this note.

## Measured

- Item 7's done-criterion on `2f0e6f70`: `tests/tier2/test_guard_numbers.py` and
  `tests/tier2/test_exclusion_2wcd_walk.py` under `--nightly`, `-n 2`: 8 passed in 110.16 s, exit 0, on
  `linux-x86_64/X86_V3`; every walk's same-mesh drift 0.000e+00, `2wcd-shell` and `guard-density-continuity`
  included.
- Measured (plan): 1 session, 2 sub-agents, 0.9 agent hours, 4 touches; claude-fable-5-2 0.15 M out, 20 M
  cached, claude-opus-5-5 0.06 M out, 10 M cached.
- Measured (implement, to item 4): 1 session, 3 sub-agents, 1.4 agent hours, 1 touch; claude-opus-5-5 0.09 M
  out, 25 M cached.
- Reading: agent-a5c82457bd3de199c (np-implement wp 7.09, first window) 11,709 words of project text before
  the first edit; agent-a1e0a1746838d9206 3,387 words; agent-ab12009a17df32616 9,097 words.

## Decided

- Item 7's fold is `--update`, not `--replace` (its Outcome says why); the exclusion layer's +0.022 pN is a probe,
  not logged by the test.

## Open

None.

## Next

Item 9, the drawn equations (D7; REV-255), as the plan's *Implementation details*, item 9, says. Start in
`src/nanopnp/physics/terms.py:written` (line 92), giving it `*, constant=(), driver="average"` and a table mapping
`diffusivity`, `mobility`, `viscosity`, `permittivity` and `density` to the corrected symbol and its `X^0`; then
its one caller, `src/nanopnp/gui/web/physics_tools.py:draw_equations` (line 936), passing the leaves the page
shows. The item changes a screen: read the `impeccable:impeccable` craft floor first, and run
`/np-gui render <target>` and read the changed screen before the commit (`np-implement/wp.md`, *How the work
lands*). Out of test scope (§8.2.13 N1): done when the code and the review say so. Then item 10.
