# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.08 and WP7.18 merged, WP7.09 reviewed, awaiting its
merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is built: the flow's equation can take, as a setting that is off unless chosen,
the term for how the water's density changes along the flow. Measured on the five ClyA cases and a charged
example pore, it changes no compared number by more than a quarter of a thousandth, so the setting stays off. The
force on a molecule in the pore counts the pore's own charge in the water, the step in permittivity where
protein meets membrane is smoothed, and the workbench's equations follow the corrections switched off.

**Cost.** The review and the merge. Every stored solve is computed again once.

**What could go wrong.** The review could find a fault in the new force or the smoothing: the ship fixes it, and
the checks with known answers catch a wrong sign.

**Your call.** The pull request's merge, after its review.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.08 and WP7.18 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md),
  [WP7.06](wp7.06-the-shells-numbers-into-the-library.md), [WP7.07](wp7.07-the-librarys-shape.md),
  [WP7.08](wp7.08-the-entry-points.md), [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.04-1 and
  REV-7.05-1 stay open for WP7.11, REV-7.08-1 and REV-7.18-1 for Phase 8, and REV-7.18-3 is open.
- **WP7.09, the model's open terms, is reviewed** ([its plan](wp7.09-the-models-open-terms.md);
  [the rulings](../../../specification/history/wp7.09-the-models-open-terms.md), RUL-7.09-1 to RUL-7.09-3): PHY-07's
  density continuity behind `physics.density_continuity`, measured (NUM-04's NOTE); NUM-28's pore-charge force; the
  blend's continuous `ε_p`; the drawn equations; the correction file's comments. REV-223, REV-224, REV-230 and
  REV-257 are fixed, and REV-255's equations; REV-7.09-1 (grad-div under the density continuity) is open for Phase 12.
- **Next:** the author merges pull request 714 (the next alpha tag); then WP7.10's plan.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); the paper's
  figure data (the close).
