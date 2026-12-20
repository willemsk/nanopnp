# WP8.14 hand-off, plan draft

- **Step:** Plan, at *Putting the decisions to the author* of `np-plan/wp.md`. The draft holds a short *Execution
  brief*, `### Decisions` (D1 to D14) and `### Grounding`; every other section is still to write. Fable 5.2 at high;
  lanes serial, by the author.
- **Done:** `docs: WP8.14 plan draft` (this commit): the draft, REV-8.14-1 and this note.
- **Measured:** 2,958 words in the draft, 1,733 of them outside `### Grounding`.
  `files.rcsb.org/download/<ID>.cif.gz` answers 200, an unknown ID 404. On 1UUN's assembly file, `protein_chains`
  reads 8 chains and `orient_pore`'s file reads back as 3. Comparable packages measured 4.8 to 11.6 agent hours;
  the estimate for one package is about 4 sessions, 14 to 24 agent hours and about 6 touches.
- **Decided:** The carrying session relayed two additions in the author's words on 20 December 2026, each to be
  recorded as a ruling row of WP8.14's record: "the molecular suite does not have a "+" icon, so I could not load a
  structure starting from a empty project" (D5; amends WB-110 and RUL-8.20-2's holds, and takes REV-242's first
  point from WP8.17), and "In continuum, I could not set the permittivities, as it was interpreting my numeric
  input as strings", answered "Fold it into WP8.14" (D12). The second's cause is read, not run. Decided by the plan and told in the round's
  brief: the fetch downloads the deposited entry as mmCIF and is `nanopnp project fetch`; a trajectory is copied
  into the inputs; no playback of frames; the strip takes *Cut*; the opening list holds no layer of the tool's
  residues.
- **Open:**
  1. "WP8.14 is entered in the Phase 8 plan as one step of eleven additions to Molecular and Meso, and you added
     two today. Planned out, it is larger than the results extended (WP8.24), and its plan runs past the length a
     plan is allowed, which the workflow settles by a split or by your ruling. Should it stay one package or become
     two? (Size, D1)"
  2. "The structure's layers let you choose how a molecule is drawn: a list in which each layer draws a part of the
     structure in a style, a colour and an opacity. Today each molecule view has one Representation choice, kept
     until the workbench closes. You ruled that Molecular's and Meso's views all draw the list; whether they share
     one list, and whether it outlives the session, is not ruled. Whose is the list, and how long is it kept? (The
     layer list, D2; WB-49)"
  3. "You noted that Molecular has no +, so an empty project cannot take a structure. The + will make an empty
     molecular model whose first structure file is browsed, sent, dropped on the empty molecule or fetched. A
     model's file cannot hold a structure without its point group (C12 for ClyA), and the earlier review left the
     way out to you. How should a new model's first structure take its point group? (A new molecular model, D5;
     REV-242)"
- **Next:** Read the draft, `docs/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md`. Record
  the three answers and the two relayed additions as RUL-8.14-1 to RUL-8.14-5 in
  `specification/history/wp8.14-the-structures-layers-and-moleculars-second-pass.md` with its `.holds.yaml`
  (`np-plan/rulings.md`), set D1, D2, D5 and D12 to what was ruled, and amend the phase plan's WP8.14 and WP8.17
  entries with `phase-8-record.md` if the scope moved. Then follow `np-plan/write.md` from *Work items*: the In
  brief, the remaining sections, VER-116 with its Appendix A row, WB-125 onwards, the ledger's lines, `current.md`,
  the self-check, and `docs: WP8.14 implementation plan`. An answer of two packages needs `/np-plan amend 8`
  first: hand back `BLOCKED` naming it.
