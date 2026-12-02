# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.05 merged, WP7.18 planned, its plan on its pull request for the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: a physics model can give its solved fields names of your own, such
as V for the potential, written in the physics part of a case or a model file or in a new Variable names table of
the workbench's Physics settings. Every formula over that model's runs reads them. Renaming solves nothing again,
and the case file's format takes a new version that still reads today's files.

**Cost.** One carried session, about two agent hours; your touches are the plan's merge and the package's.

**What could go wrong.** Maps and plot labels keep the program's own names until the workbench's rebuild. A clash
of names is refused before anything is solved.

**Your call.** Nothing is open: you ruled where names are written and how two runs compare. Merge the plan.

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
- **WP7.18, a field's name in the physics model, is planned**
  ([its plan](wp7.18-a-fields-name-in-the-physics-model.md);
  [the rulings](../../../specification/history/wp7.18-a-fields-name-in-the-physics-model.md), RUL-7.18-1,
  RUL-7.18-2): VER-93 is born; REV-7.18-1, a map's labels by the names, is deferred to Phase 8.
- **Next:** `/np-plan wp 7.18 review`, the plan's self-check, then the author merges the plan; then
  `/np-carry wp 7.18` builds it from `main`. **By scope after it:** `/np-plan wp 7.06`, the shell's numbers into
  the library.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
