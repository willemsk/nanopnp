# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.14 and WP7.18 merged, WP7.15's plan awaiting its
merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: a second order of the solver's steps, the salt-dependent
corrections switched on last, at the salt asked for, is tried at the four extreme operating points on a charged
tube and on the worked example's protein pore. It replaces today's order only if it reaches every point and the
seven stored check runs that use it move by less than one part in a million.

**Cost.** The plan's merge, then one carried build of three to five agent hours and about six machine hours.

**What could go wrong.** The new order fails a point or moves a stored number: today's order then stays.

**Your call.** The plan's merge.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.09 and WP7.18 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md),
  [WP7.06](wp7.06-the-shells-numbers-into-the-library.md), [WP7.07](wp7.07-the-librarys-shape.md),
  [WP7.08](wp7.08-the-entry-points.md), [WP7.09](wp7.09-the-models-open-terms.md),
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.08-1 and REV-7.18-1 stay open for Phase 8, REV-7.09-1 for Phase 12, and REV-7.18-3 is open.
- **WP7.10, unequal reservoirs, is merged** ([its plan](wp7.10-unequal-reservoirs.md);
  [the rulings](../../../specification/history/wp7.10-unequal-reservoirs.md), RUL-7.10-1 to RUL-7.10-3):
  `electrolyte.trans_concentration_M`, Ag/AgCl electrodes, the reversal potential and the slope (VER-95).
- **WP7.11, the tolerances argued and the exports, is merged** ([its plan](wp7.11-the-tolerances-argued-and-the-exports.md);
  [the rulings](../../../specification/history/wp7.11-the-tolerances-argued-and-the-exports.md), RUL-7.11-1 to
  RUL-7.11-4): `nanopnp export` (FR-28); `wall_current_A`; NUM-16's and NUM-08's tolerances argued; VER-96, VER-97.
- **WP7.12, the verification ledger, is merged and tagged (the next alpha of `v0.8.0`)** ([its plan](wp7.12-the-verification-ledger.md);
  [the rulings](../../../specification/history/wp7.12-the-verification-ledger.md), RUL-7.12-1 to RUL-7.12-3):
  the ledger (FR-45); VER-98, VER-99; REV-7.12-1 is open.
- **WP7.13, the mesh-error estimate, is merged and tagged (the next alpha of `v0.8.0`)** ([its plan](wp7.13-the-mesh-error-estimate.md);
  [the rulings](../../../specification/history/wp7.13-the-mesh-error-estimate.md), RUL-7.13-1, RUL-7.13-2):
  `nanopnp mesh-error` (FR-46); VER-100.
- **WP7.14, the refusals reworded, is merged and tagged (the next alpha of `v0.8.0`)** ([its plan](wp7.14-the-refusals-reworded.md);
  [the rulings](../../../specification/history/wp7.14-the-refusals-reworded.md), RUL-7.14-1 to RUL-7.14-3):
  FR-35's plain style; VER-88 (e).
- **WP7.15, the continuation trial, is planned** ([its plan](wp7.15-the-continuation-trial.md);
  [the rulings](../../../specification/history/wp7.15-the-continuation-trial.md), RUL-7.15-1, RUL-7.15-2): the
  corrections switched on at the target salt, at FR-17's corners on a charged tube and example 07's pore; a full
  pass amends NUM-18 and re-pins the seven ladder walks within 10⁻⁶ (NUM-18's NOTE on the trial).
- **Next:** the author merges WP7.15's plan; then `/np-carry wp 7.15` builds it.
- **Waiting on the author, later:** the paper's figure data (the close).
