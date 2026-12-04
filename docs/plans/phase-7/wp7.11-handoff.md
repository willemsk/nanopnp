# WP7.11 hand-off

## Step

Plan, first helper: the draft is committed, written for the recommended answers of D3, D5 and D8, the
author's. No ruling record, specification edit, position page or pull request exists.

## Done

- `docs: WP7.11 plan draft`: `wp7.11-the-tolerances-argued-and-the-exports.md` (D1 to D10, grounded on
  `453fa23`, with implementation details, items and verification).

## Measured

- The draft: 3,351 words of 3,850; 1,039 in Grounding, 668 of 1,100 in Implementation details, 1,644 of 1,650
  outside; 274 of 275 in the In brief.
- Lanes (minutes): items 1 to 4, 35, 30, 35, 25; 5 to 7, 40, 30, 20; 9 and 10, 25, 15. Serial 255; lanes
  190 (serial items 40, lane A 137 with four gates at 7, start 5, join 10): 65 saved, 25%. Without item 3:
  220 and 154, 30%.

## Decided

- The author chose Fable 5.2 at high effort to plan, and "Lanes where they pay" (RUL-p722-1).
- D1 restores the solve from the store; it does not export from `fields.npz` alone, as the phase plan's WP7.04
  line has it, since that file lacks four fields today's export holds. The values are the file's, by the same
  sampling (VER-96 (a)). A close call for the report.
- `outputs: [fields]` stays; no existing command changes.
- VER-96 (Tier 1) and VER-97 (Tier 2) are free; the finishing commit claims them, VER-97 only under question
  2's recommendation.
- A headless ParaView 5.13.3 downloaded; the permission system refused to run it, and no way around was tried.
  VTK 9.7.2 ran in a throwaway environment, outside the project.

## Open

1. "What should a run solved with third-order elements export?" Options: "A file that holds it exactly
   (Recommended)"; "Nine small triangles per cell"; "Six points, the order stated".
2. "Should a run state how much current its map shows entering the pore's wall?" Options: "State the measured
   share (Recommended)"; "No number"; "Leave it to the mesh-error package".
3. "How should the question of what ParaView shows be closed?" Options: "I open three files (Recommended)";
   "Close it on VTK's reading"; "Carry it to Phase 8".

## Next

Read the draft, `.claude/skills/np-plan/rulings.md` and `review.md`. Record RUL-7.11-1 to RUL-7.11-3 in
`specification/history/wp7.11-the-tolerances-argued-and-the-exports.md` with its `.holds.yaml`, and set each
*Why/source*. An answer off the recommendation moves the draft:

- Question 1, "Nine small triangles": item 1 writes a ten-node set as XDMF `triangle`, nine rows a cell, in
  the cell's node numbers (0, 3, 8), (3, 4, 9), (3, 9, 8), (4, 1, 5), (4, 5, 9), (9, 5, 6), (8, 9, 7),
  (9, 6, 7), (7, 6, 2); VER-96 (d) reads them from the XDMF. "Six points": `export_fields` keeps
  `own_nodes=False`, and VER-96 (d) goes. Either way item 7's third file is an XDMF.
- Question 2, "No number" or "Leave it": item 3, VER-96 (e), VER-97, `tests/tier2/test_wall_current.py` and
  item 2's `wall` lines go; renumber, and D10 reads 220 and 154. "Leave it": REV-7.05-1 stays open for WP7.13,
  named in the phase plan's entry.
- Question 3, "Close it on VTK's reading": item 10 sets REV-285 `fixed`. "Carry": REV-285 is placed in Phase 8.
  Under the recommendation it stays `accepted`, and the package's pull request lists what the author opens.

Then the finishing commit: VER-96 and VER-97 in their tier tables and Appendix A; FR-28's Appendix A row;
IF-07's NOTE (the schema, `fields`, the densities, the ten-node file), §5.3.3's NOTE (`wall_current_A`) and
§3.1's NOTE (the wall share); the phase plan's WP7.11 entry and *What the author supplies* row;
`docs/plans/phase-7/current.md`; the status line; the self-check; `docs: WP7.11 implementation plan`; the pull
request `docs: plan WP7.11: The tolerances argued and the exports`.
