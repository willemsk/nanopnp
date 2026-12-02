# WP7.05 hand-off

## Step

Plan, second helper (Fable 5.2 at high): round one's answers are read, none recorded; a second round of three
questions is with the author. The draft stands as committed in `c1f7b4a`.

## Done

- `docs: WP7.05 hand-off, plan`: this note alone.

## Measured

- 3,144 words in the draft: 820 in Grounding, 1,051 in Implementation details (cap 1,100), 1,273 outside both
  (cap 1,650) before an In brief of about 250.

## Decided

- Round one, verbatim. Field names: "Short symbols. Qeustion: Is the goal here to define the fields and variables
  used throughout the program? Where some are added by the physics (and can potentially also be renamed), some
  are added by the user, and can be constants, formulas, etc. Much like it is done in COMSOL. Is this
  understanding correct?" Ready-made: "All three now".
- Not recorded: the first carries a question back (`.claude/workflow/author.md`); the second opens the
  amendment's ruling round, which commits nothing (`np-plan/amend.md`).
- The author was answered: partly. A study's variables, before the solve (FR-39), and the definitions, after
  it, are two lists; no user's formula enters the equations; the physics' names are fixed, a second name being
  a definition, `V = phi`; the draft's formula reads no study's variable.
- Read on `c1f7b4a`: a run's `manifest.json` holds `inputs.variables.definitions`, each
  `{written, value, unit}` (`io/models.py:VariableRecord.manifest`). A species' flux exists only closed with a test
  function (`post/qoi.py:_indicator_integrals`, on `physics/coupled.py:coupled_slots`' `FLUX` slot);
  `post/export.py:sampled_fields` samples `model.fields` alone; NUM-23 forbids the current from the sampled flux.
- Phase 6's BN1 placed an added package by renumbering the later ones.
- The finishing commit still owes: the In brief; the work items with executors and done-criteria; VER-92's row
  in `specification/07-verification/02-tier-1.md` and Appendix A's rows of FR-32 and FR-39; a NOTE on a
  definition beside §3.1's NOTE on a field read between its nodes, stating D2 to D4 as ruled; §5.1's rows of
  `post/` and `api/`, and `CLAUDE.md`'s; the record `specification/history/wp7.05-the-definitions.md` with its
  `.holds.yaml`; the stream's `current.md`; the phase plan's WP7.05 entry.

## Open

1. "Can the names the physics gives the solved fields be changed?" Options: "Fixed, alias by a line
   (Recommended)"; "Renamable per project".
2. "May a formula over a solved run also read the study's variables?" Options: "Yes, read them (Recommended)";
   "No, keep them apart".
3. "How is each ion's current density delivered?" Options: "A second package, next (Recommended)"; "With the
   exports package"; "One larger package".

## Next

Read the draft, `docs/plans/phase-7/wp7.05-the-definitions.md`. Record RUL-7.05-1 (the names: both rounds'
answers), RUL-7.05-2 (the list: "All three now", with answer 3) and RUL-7.05-3 (the study's variables), as
`.claude/skills/np-plan/rulings.md` says. Then, by answer:

1. "Renamable per project": D2 stays; write `docs/project/review/REV-7.05-<k>.md` for Phase 8's results file.
2. "Yes": `RunData.definitions` passes the manifest's variables as exact constants with their units; a name the
   run already offers wins, and `Definitions` lists each hidden one. Add it to D2, the Grounding, Item 4 and a
   part of VER-92, trimming Implementation details under its cap. "No": a review item for Phase 8.
3. "A second package, next": follow `np-plan/amend.md` first, RUL-P7.2-1 in a record
   `specification/history/phase-7.2-<slug>.md`, the new entry after WP7.05's and the old text in
   `phase-7-record.md`, committed `docs: amend the Phase 7 plan — each ion's current density`; D4 then names
   that package. "With the exports package": D4 as drafted, with REV-7.05-1 and WP7.11's
   entry amended the same way. "One larger package": ground the flux's sampling, add it, and record the caps as
   waived by the ruling.

Write what *Decided* lists as owed, run the self-check of `.claude/skills/np-plan/review.md`, count the plan's
words with `wc -w`, and commit `docs: WP7.05 implementation plan`.
