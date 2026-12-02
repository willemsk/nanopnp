# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.04 merged, WP7.05 built, reviewed and on its pull request for CI and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The fifth package is built. The library evaluates a formula you write over a finished run: at
any point of a map or a cut it reads the solved fields by short names, the point's position, the run's reported
numbers and its study's variables, and checks the formula's units first. A ready-made list comes with it: the
flow speed, the space charge and each ion's current density, which a run's stored fields now hold. Nothing shows
on screen yet. No reported number moves.

**Cost.** One carried session, about two agent hours; your touch is the package's merge. A run's file of fields
grows by a fifth.

**What could go wrong.** Near a charged wall on a coarse mesh, the current-density map shows current entering the
wall, 42% of the largest value in the shipped charged example. You ruled it shipped as solved, with this stated
in the guide and beside the variable; arrows pointing into a wall are the sign.

**Your call.** Merge WP7.05 once CI is green. The review left one low item, REV-7.05-2: an expression with a
computed decimal exponent, such as `a**(0.1111*3)`, can pass the check and then be refused at evaluation.
*Recommendation:* merge it and settle that item in Phase 8's tree.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.04 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md)), WP7.04 tagged `v0.8.0-alpha.4`; REV-7.04-1 stays open for WP7.11.
- **WP7.05, the definitions, is built** ([its plan](wp7.05-the-definitions.md);
  [the rulings](../../../specification/history/wp7.05-the-definitions.md), RUL-7.05-1 to RUL-7.05-5): VER-92 passes
  in `tests/tier1/test_definitions.py` and `tests/tier1/test_results.py`; REV-7.05-1 stays open for WP7.11.
  The review fixed seven findings and left REV-7.05-2 (a computed float exponent can differ by an ulp between the
  check and the evaluation).
- **Next:** the author merges WP7.05 once CI is green; it is tagged by the repository.
  **By scope after it:** `/np-plan wp 7.18`, a field's name in the physics model.
- **Waiting on the author, later:** how two runs whose field names differ are compared (WP7.18's plan); the
  boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning (WP7.09's plan); a pore shape's
  interface (WP7.08's plan); the paper's figure data (the close).
