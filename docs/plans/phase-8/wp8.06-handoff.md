# WP8.06 hand-off

## Step

plan. The draft is committed; its three questions for the author are handed back. The rulings, the amendments
to the specification, the self-check and the plan's PR remain.

## Done

- `d41cdf4` docs: WP8.06 plan draft

## Measured

- The plan's words: 3,694 (cap 3,850); *Implementation details* 1,099 (cap 1,100); outside *Grounding* and the
  details 1,907 (cap 1,650); *In brief* 271 (cap 275).
- Of the 1,907, about 215 are the oracles of VER-104 and VER-102 (j), (k) in *Verification*.
- Lanes: serial 940 minutes, lanes 704, the shorter lane 251; saved 236, 25.1% of serial.

## Decided

- The first helper wrote no clause, no ruling and no review item: the draft's *To amend with the plan* is all
  open.
- The lanes pass RUL-p722-2 by 0.1 of a point. It is a close call for the report.
- The plan's own close calls for the report: C1 and C2 are measured on the gallery's plane under the fixture,
  not on a project; D6's look is shared by a browser's tabs; D2 widens the interface's version 0 nine ways.
- `docs/plans/phase-8/current.md` says REV-8.04-6 to REV-8.04-9 are open; 6 to 8 are `fixed`. Correct the
  line with the plan.

## Open

1. Where do a suite's tools stand in the new frame? Recommended: rows under the model in the tree; else tabs
   at the head of the properties pane; else all tools stacked in the pane (D3).
2. What is an exposed value first called? Recommended: its short name kept, the label shown first; else names
   may be words; else asked for on exposing (D9, REV-262's first).
3. How does Exposed values show its list? Recommended: a table in the view, the list as one box; else the
   study's own rows, read-only, in the pane; else as today (D10, REV-262's second).

## Next

Read `.claude/skills/np-plan/rulings.md`, then `docs/plans/phase-8/wp8.06-physics.md`. Then, with the author's
answers from your prompt:

1. Record each as `RUL-8.06-1` to `-3` in `specification/history/wp8.06-physics.md`, with its holds file as
   `wp8.05-the-shared-views.holds.yaml` has one, and a WB row each from WB-75 in `docs/design/workbench.md`.
   Set D3, D9 and D10 to "ruled by the author". Where an answer is not the recommended one, change *In brief*,
   the details and the items it moves: D3 moves the host's paragraph and item 3; D9 moves §5.3.1's rule and
   `set_exposed`; D10 moves `exposed(model)` and `views:table`.
2. Write VER-104 and VER-102's (j) and (k) into `specification/07-verification/02-tier-1.md` and Appendix A
   from the plan's *Verification* rows, then cut those two rows' oracles to "As VER-104 states" and "As VER-102
   (j) and (k) state". That brings the outside count to about 1,690: trim 40 words more.
3. Amend §5.3.5's NOTE (a served write names its project's folder), ADR-004's *Plugins* (a served tool, the
   form's tables, notes and mathematics, a tool's rows and views, `views:table`, `Marks.context`), and §7.6's
   NOTE; add REV-262's ruling line; close the phase plan's open decisions 5 and 6; update `current.md`.
4. Replace the plan's status line, empty *Open questions*, run *The self-check* of
   `.claude/skills/np-plan/review.md`, and follow `wp.md`'s finish: commit `docs: WP8.06 implementation plan`,
   open the PR `docs: plan WP8.06: Physics`, hand back `DONE`.

First command: `uv run .claude/scripts/clause.py VER-102`.
