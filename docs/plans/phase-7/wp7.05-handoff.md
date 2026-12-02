# WP7.05 hand-off

## Step

Plan, third helper (Fable 5.2 at high): round two's answers are read, two of them recorded and written into the
draft; the first was a question back, so a third round of two questions is with the author.

## Done

- `docs: WP7.05 hand-off, plan`: the draft's D2, D4 and new D9 with their facts, details and VER-92 parts (f)
  and (g); the record of RUL-7.05-1 to RUL-7.05-3; the phase plan's amended WP7.05 entry; this note.

## Measured

- 4,523 words in the draft: 1,330 in Grounding, 1,415 in Implementation details (cap 1,100), 1,778 outside both
  (cap 1,650) before an In brief of about 250. RUL-7.05-2 exceeds the caps; trim prose only.

## Decided

- Round two, verbatim. Names: "Renamable per project sounds like the better option, but then where is that
  renaming happening? Where does the user change it in the command line mode, and where in the GUI mode?" Study
  values: "Yes, read them (Recommended)". Ion currents: "One larger package".
- The first is no ruling (`.claude/workflow/author.md`); the author was answered with the places, in the
  round's brief.
- Round one's "Short symbols" and "All three now" stand, by the main session's word.
- D9's error at a charged wall is new since the author chose the larger package, so its delivery is asked.
- The finishing commit still owes: the In brief; the work items with executors, done-criteria and the checkpoint;
  VER-92's row in `specification/07-verification/02-tier-1.md` and Appendix A's rows of FR-32 and FR-39; the NOTE
  on a definition beside §3.1's NOTE on a field read between its nodes, stating D2, D3, D4 and D9 as ruled, D9's
  with NUM-23, the stabilisation's part it lacks and the measured wall error; §5.3.5's sentence, the study's
  variables added; §5.1's rows of `post/` and `api/`, and `CLAUDE.md`'s; the `.holds.yaml` lines set to their
  clauses; `REV-7.05-1`, the density in the XDMF export, for WP7.11; the stream's `current.md`; the status line.

## Open

1. "May a project change the names the physics gives the solved fields, and where?" Options: "Fixed, own name by
   a line (Recommended)"; "A table in the results"; "In the physics model".
2. "How is each ion's current density delivered, given its error at a charged wall?" Options: "As solved, limits
   stated (Recommended)"; "With a caution on coarse runs"; "Move it to the exports".

## Next

Read the draft, `docs/plans/phase-7/wp7.05-the-definitions.md`, and the record. Add RUL-7.05-4 (the renaming) and
RUL-7.05-5 (the delivery) as `.claude/skills/np-plan/rulings.md` says, each with its `.holds.yaml` line. By answer:

1. "Fixed": D2 as drafted. "A table in the results": `for_fields` and `RunData.definitions` take `names`, a
   symbol to the project's name, checked as an entry's name, the symbol then unknown; a part of VER-92; a review
   item for Phase 8's `results.yaml` table and its screen. "In the physics model": D2 as drafted for this
   package, then `np-plan/amend.md` for a package of its own, RUL-P7.2-1.
2. "As solved": D9 as drafted. "With a caution": ground `mesh/sizing.py` and the manifest's
   `geometry_and_mesh.sizing.wall` (`wall_h_nm`, `debye_length_nm`; absent for a supplied mesh), then add
   `Definitions.caution(name)`, a sentence for an entry reading a `j_` component where the wall size exceeds a
   fifth of the Debye length or is not recorded. "Move it": take D9, Item 3 and part (g) out, D4's `j_` entries
   too; `REV-7.05-1` carries them with the measurements to WP7.11, whose phase entry is amended; RUL-7.05-2's
   first cell gets the pointer; restore the phase plan's verification row.

Write what *Decided* lists as owed, run the self-check of `.claude/skills/np-plan/review.md`, count the plan's
words with `wc -w`, and commit `docs: WP7.05 implementation plan`.
