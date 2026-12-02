# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.05 merged, WP7.18 reviewed, its pull request #700 awaiting CI and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** A physics model can now give its solved fields names of your own, such as V for the potential,
written in the physics part of a case or a model file or in the new Variable names tool of the workbench's Physics
settings. Every formula over that model's runs reads them. Renaming solves nothing again, and the case file's
format is version 0.8, which still reads version 0.6 files.

**Cost.** The rest of one carried session: the review and CI. Your touch is the package's merge.

**What could go wrong.** Maps and plot labels keep the program's own names until the workbench's rebuild. A clash
of names is refused before anything is solved.

**Your call.** Nothing is open. Merge the package once its review and CI pass.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.05 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md)); REV-7.04-1 and REV-7.05-1 stay open for
  WP7.11.
- **WP7.18, a field's name in the physics model, is reviewed and awaits the merge (PR #700; the next alpha of the open series)**
  ([its plan](wp7.18-a-fields-name-in-the-physics-model.md);
  [the rulings](../../../specification/history/wp7.18-a-fields-name-in-the-physics-model.md), RUL-7.18-1,
  RUL-7.18-2): VER-93 passes; REV-7.18-1, a map's labels by the names, is deferred to Phase 8; REV-7.18-2 and REV-7.18-3 are open.
- **Next:** the author merges WP7.18. **By scope after it:** `/np-plan wp 7.06`,
  the shell's numbers into the library.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
