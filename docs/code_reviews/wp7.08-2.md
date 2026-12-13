# Code review wp7.08-2: the fix of REV-7.08-1

2026-12-03 · PR #710, head `c87c488` on base `634663d` · scope: the fix's diff alone, `git diff 634663d..c87c488`
(6 files), against [REV-7.08-1](../project/review/REV-7.08-1.md), finding 8 of [wp7.08](wp7.08.md), §5.3.1's NOTE
on `geometry.pore` and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with no hunt as input ·
status: completed.

Tests run after the fix: `test_pore_shapes`, `test_gui_viewmodels`, `test_region` and `test_idealised_pore`, all in
`tests/tier1`: 45 passed. The commit hook ran Tier 1 at the commit. No `gate.sh run`, `--nightly`, benchmark or
sweep. Line numbers are from the reviewed head.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/geometry/pore.py:257` | Axis 1 (§8.4.2). `outlines_nm`'s summary says the lumen's outline runs "from the axis". For a drawing, `face_loop` starts the loop at its lowest point, and a mouth curved below the membrane, the fix's own test case, puts that point mid-arc, so `pore_nm` starts off the axis. Nothing reads `pore_nm`'s order any more (every reader takes it as a closed polygon), so the claim is only false prose. Confirmed | Fixed (this report's commit): the summary names the outlines and the wall lines and claims no start |

## Checked and found true

- **`edge_lines` chains the edges.** Each piece joins at either end of the growing line, in either orientation, so
  a chain grows to its full length whichever piece starts it. Each line is then turned to start at its lower end,
  `(z, r)` least, and the lines are sorted on their first points. Run outside the suite on a four-piece wall in
  mixed orientations with a disconnected two-piece wall beside it, all 720 orders of the pieces gave one result,
  two lines each from its lower end. §5.3.1's NOTE asks for one `wall` edge at least, so disconnected walls are
  admitted, and they give one line each. `set(shape.edges)` drops the edge that a glued shape lists once per face.
- **An outline pore and the cylinder keep their wall.** The old line was `pore_nm[1:-1]` of
  `[(0, -h/2), *wall, (0, h/2)]`, which is `wall`; the new `wall_nm` is `(wall,)`, in the order the record keeps,
  from `z = -h/2`. A structure's pore still draws its closed polygon.
- **No key, record, region, mesh or solve moves.** `RegionOutlines` is a display type that no hash reads.
  `IdealisedRegionRecord`'s fields and `summary` are unchanged, and the asserted cylinder case hash and region key
  are untouched. `wall_nm` defaults to `()`, so `StructureRegionRecord.outlines_nm` needs no change.
- **The view.** `_part_lines` gives one `picked` layer per line, with ids `part`, `part-1`, …, unique, which
  `plane.js` finds by id. An unknown part gives no layer, as `None` did before.
- **The test fails on the old line.** With the picked line rebuilt from `pore_nm[1:-1]`, outside the suite, the
  test fails at its wall-points assertion, since the mouth's samples are in the line; on the head it passes. Its
  subject is how a named boundary's edges chain (§5.3.1's `wall`), a geometry mechanism, so it is in §8.2.13 N1's
  scope.
- **Prose (§8.4.2).** The new public `edge_lines` and the field `wall_nm` have docstrings with no history; the
  test has none, and its one comment says what failure it catches.

This report and finding 1's fix are one commit, `docs: code review wp7.08-2`.
