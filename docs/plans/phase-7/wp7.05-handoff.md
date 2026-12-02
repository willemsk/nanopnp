# WP7.05 hand-off

## Step

Plan, first helper: the draft is written and grounded on `70413af`; two decisions, D2 and D4, are with the
author.

## Done

- `docs: WP7.05 plan draft`: `docs/plans/phase-7/wp7.05-the-definitions.md` and this note.

## Measured

By spikes outside the repository, on the code at `70413af`:

- 9.7 × 10⁻¹⁶: the largest relative difference between a NumPy walk of `_parse`'s trees and `_Evaluator`, over
  D7's fourteen expressions at 2,000 points each.
- 0 of 832: points of D7's grid, thirteen expressions on 64 pairs, where the array's NaN and the exact walk's
  refusal disagree.
- 0.18 s: 10⁶ points through the array walk; 0.58 ms: one exact evaluation.
- 1000: pint's root units in one volt, its root unit of mass being the gram.
- 1.2 s: the walk of `cylindrical_pore_case`; 0.03 s: its `write_fields`.
- 3,144 words in the draft: 820 in Grounding, 1,051 in Implementation details, 1,273 outside both, before the
  In brief.

## Decided

- The author picked Fable 5.2 at high effort as the planning model.
- Six of the eight decisions are decided by the plan; the draft's table gives each its source. Close calls the
  report names: a point without a value reads NaN and the evaluation never refuses (D3); `RunData` is no name
  of `nanopnp.PUBLIC` (D6); of the workbench, only the Analysis model's record and fields reads and the
  worker's write move onto the facade, the six other readers of a record staying for Phase 8 (D6); the case's
  path keeps one exact walk, so no refusal changes its order (D1).
- VER-92's tolerance, 10⁻¹², is argued in D7 from the operations' round-off, apart from the spike's number.
- The finishing commit still owes: the In brief; the work items with executors and done-criteria; VER-92's row
  in `specification/07-verification/02-tier-1.md` and Appendix A's rows of FR-32 and FR-39; a NOTE on a
  definition, beside §3.1's NOTE on a field read between its nodes, stating D2 to D4 as ruled; §5.1's rows of
  `post/` and `api/`, and `CLAUDE.md`'s; the ruling record `specification/history/wp7.05-the-definitions.md`
  with its `.holds.yaml`; `docs/project/review/REV-7.05-1.md` where D4 leaves the current density open; the
  stream's `current.md`; the phase plan's WP7.05 entry.
- The outside words are near their cap: with an In brief of 250 they reach about 1,550 of 1,650.

## Open

Two questions, handed back with their options and previews:

1. "Which names does a formula over a solved run use for the solved fields?" Options: "Short symbols
   (Recommended)"; "The stored names"; "Both spellings".
2. "How much of the library's list of ready-made variables does this package ship?" Options: "Speed and space
   charge (Recommended)"; "No list yet"; "All three now".

## Next

Read the draft, `docs/plans/phase-7/wp7.05-the-definitions.md`. Record the answers as RUL-7.05-1 and RUL-7.05-2,
as `.claude/skills/np-plan/rulings.md` says. Then:

- Where the first answer is not "Short symbols", rewrite D2, *Item 2, the names*, the library's expressions and
  part (e); for "The stored names" a symbol is the key with the unsuitable characters dropped, its suffix kept.
- Where the second is "No list yet", drop *Item 2, the library*, `valences` from D5 and D6 and the two library
  checks of part (e), and write the open item for Phase 8. Where it is "All three now", stop and propose the
  split in two packages to the author through `/np-plan amend 7`.
- Write the rest of the list under *Decided*, run the self-check of `.claude/skills/np-plan/review.md`, count
  the words with

```bash
wc -w docs/plans/phase-7/wp7.05-the-definitions.md
```

and commit `docs: WP7.05 implementation plan`.
