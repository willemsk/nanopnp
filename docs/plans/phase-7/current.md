# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.04 merged, WP7.05 planned and on its plan's pull request for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The fifth package is planned. The library will evaluate a formula you write over a finished run:
at any point of a map or a cut it reads the solved fields by short names, the point's position, the run's
reported numbers and its study's variables, and checks the formula's units first. A ready-made list comes with
it: the flow speed, the space charge and each ion's current density, which a run's stored fields will hold.
Nothing shows on screen yet. You also ruled that a field's name may be changed in the physics model: the phase
gains a package for it, built next, so it now has seventeen.

**Cost.** One carried session, about two agent hours, for the fifth package, and about as much for the new one;
your touches are the merges. A run's file of fields grows by a fifth.

**What could go wrong.** Near a charged wall on a coarse mesh, the current-density map shows current entering the
wall, 42% of the largest value in the shipped charged example. You ruled it shipped as solved, with this stated
in the guide and beside the variable; arrows pointing into a wall are the sign.

**Your call.** The merge of the fifth package's plan. *Recommendation:* merge it; every question it raised is
ruled.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.04 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md)), WP7.04 tagged `v0.8.0-alpha.4`; REV-7.04-1 stays open for WP7.11.
- **WP7.05, the definitions, is planned** ([its plan](wp7.05-the-definitions.md);
  [the rulings](../../../specification/history/wp7.05-the-definitions.md), RUL-7.05-1 to RUL-7.05-5): VER-92 is
  born with the plan, REV-7.05-1 is open for WP7.11. It depends on WP7.04, merged, and on no other stream.
- **Next:** `/np-plan wp 7.05 review`, the self-check, which the plan's helper ran under `/np-carry`; then merge
  the plan's pull request, `docs: plan WP7.05: The definitions`, and `/np-implement wp 7.05` builds from `main`.
  **By scope after it:** `/np-plan wp 7.18`, a field's name in the physics model.
- **Waiting on the author, later:** how two runs whose field names differ are compared (WP7.18's plan); the
  boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning (WP7.09's plan); a pore shape's
  interface (WP7.08's plan); the paper's figure data (the close).
