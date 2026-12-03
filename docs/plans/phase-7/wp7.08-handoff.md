# WP7.08 hand-off, ship: REV-7.08-1 fixed, its review next

## Step

Ship, after the review of PR #710. The author pulled in `REV-7.08-1` ("Fix REV-7.08-1 now."):
`np-ship/wp.md` §4. The fix is committed; its review at effort medium is next.

## Done

- `c87c488` fix: draw the workbench's wall line from the wall edges (REV-7.08-1, `status: fixed`; test
  `test_fr09_a_drawn_pores_curved_mouth_is_not_drawn_as_its_wall`).
- This commit: the report's finding-8 row to Fixed (`c87c488`), the sha in REV-7.08-1's ruling, this note.

## Measured

- `tests/tier1/test_pore_shapes.py`: 13 passed; `tests/tier1/test_gui_viewmodels.py`: 3 passed.
- The new test fails on the old wall line (`pore_nm[1:-1]`): it held the mouth arc's samples.

## Decided

- `RegionOutlines` gains `wall_nm: tuple[np.ndarray, ...] = ()`, an idealised pore's wall as lines; a
  structure's record leaves it empty. `geometry.shapes.edge_lines` chains a shape's edges of one name.
  `gui/web/plane.py`'s `_part_line` became `_part_lines`, one `picked` layer per line (`part`, `part-1`, ...).
- No content hash, record schema, region, mesh or solve moves; §5.3.1's NOTE on `geometry.pore` already
  says which edge is `wall` is the package's choice, so the specification is not amended.

## Open

None.

## Next

Hand back `REVIEW` with `agent: np-reviewer`, `effort: medium`, its prompt the review of `git diff
634663d..c87c488` alone against REV-7.08-1 and finding 8 of `docs/code_reviews/wp7.08.md`. After it: fix
any finding, amend the PR body's **Deliberately not done** to drop REV-7.08-1 (`gh pr edit 710`), delete
this note, commit `docs: WP7.08 REV-7.08-1 fixed`, and hand back `DONE` with `land: yes`.
