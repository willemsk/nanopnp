# WP7.06 hand-off

## Step

Implement, done: items 1 to 8 ticked, the package's PR opened, #705. The ship is next.

## Done

- `0f502ca` refactor: the mesh-quality bars' counts into mesh.quality (WP7.06 item 6)
- `45fe313` refactor: the axis's angles and the membrane offset into structure.orient (WP7.06 item 7)
- `de790fb` docs: WP7.06's records, changelog note and Outcome (WP7.06 item 8)
- the ticks of items 6 to 8, each a `docs: tick WP7.06 item <k>` commit; this note.
- PR #705, `feat: WP7.06 — the shell's numbers into the library`, opened at `33fa60f`; the land brings it to these
  commits.

## Measured

- 27 passed: `tests/tier1/test_mesh_quality.py`, after item 6.
- 87 passed: `tests/tier1/test_structure_axis.py`, after item 7.
- `decisions.py --check` exit 0, after item 8.

## Decided

- `quality_histogram`'s `at_or_under_floor` counts `values <= QUALITY_FLOOR`, as the shell's line did.
- `angles_of_axis` is exact; the shell's `_angles_of` keeps the rounding to three decimals and azimuth 0 where the
  rounded tilt is 0. `off_membrane_nm` returns the signed offset, centroid less centre; the warning's words use its
  size.
- No `/np-gui render` ran for items 1 to 8: no drawing code changed, and the one screen change is the count of an
  element exactly on a bar's edge. The PR's *Deliberately not done* says so; the review may ask for it.
- The PR's Verification leaves the push gate and the docs build unticked: the land runs them, and the ship ticks.
- The PR's **Measured** holds the prompt's four lines; this helper's own line (implement, items 6 to 8) is the
  carry's to add, as a helper runs no `usage.py`.

## Open

None.

## Next

Run `/np-ship wp 7.06` on PR #705: read `.claude/skills/np-ship/SKILL.md` and its `wp.md`, then hand back
`REVIEW` for the full review, the hunt's findings to be added by the main session.
