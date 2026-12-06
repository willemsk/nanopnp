# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.16 and WP7.18 merged, WP7.17, the close, built and
in its ship.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The close of Phase 7 is built. For the first time the program solved the paper's own pore with
its fixed charge, at nine voltages in each of three salts: every point converged, and the current lies within 1.2 %
of the paper's, the selectivity, rectification and water flow as close, in bands and not as a pass or a fail. The
five points on the pore shape the program builds itself were refused at one histidine of the charge files. Two small
review items are fixed and five placed for later phases; the report of the phase is written. Version 0.8.0 follows
the ship.

**Cost.** One carried session, 2.4 agent hours so far, 1.6 machine hours for the comparison.

**What could go wrong.** The ship runs the three platforms and the whole solve; a leg that fails holds the release.

**Your call.** At the ship: REV-7.17-1, the histidine, and REV-7.17-2, two costs over the speed-up's limit on a
24-core machine; then the merge.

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
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.18-1 is deferred to Phase 8 and REV-7.09-1 accepted for Phase 12; REV-7.08-1 and REV-7.18-3 are fixed.
- **WP7.10, unequal reservoirs, is merged** ([its plan](wp7.10-unequal-reservoirs.md);
  [the rulings](../../../specification/history/wp7.10-unequal-reservoirs.md), RUL-7.10-1 to RUL-7.10-3):
  `electrolyte.trans_concentration_M`, Ag/AgCl electrodes, the reversal potential and the slope (VER-95).
- **WP7.11, the tolerances argued and the exports, is merged** ([its plan](wp7.11-the-tolerances-argued-and-the-exports.md);
  [the rulings](../../../specification/history/wp7.11-the-tolerances-argued-and-the-exports.md), RUL-7.11-1 to
  RUL-7.11-4): `nanopnp export` (FR-28); `wall_current_A`; NUM-16's and NUM-08's tolerances argued; VER-96, VER-97.
- **WP7.12 to WP7.15 are merged and tagged (alphas of `v0.8.0`)**: [the ledger](wp7.12-the-verification-ledger.md)
  (FR-45; REV-7.12-1 fixed by the close), [the mesh-error estimate](wp7.13-the-mesh-error-estimate.md) (FR-46),
  [the refusals reworded](wp7.14-the-refusals-reworded.md) (FR-35) and
  [the continuation trial](wp7.15-the-continuation-trial.md), whose miss leaves NUM-18's ladder standing
  (REV-7.15-1 to REV-7.15-3 accepted for Phase 12).
- **WP7.16, the speed-up, is merged** ([its plan](wp7.16-the-speed-up.md);
  [the rulings](../../../specification/history/wp7.16-the-speed-up.md), RUL-7.16-1 to RUL-7.16-5): the assembly on
  every core, the held factorisation, QR-07's 2,000 s and 9.6 GiB; REV-7.16-1 deferred to the next package that touches stage 3.
- **WP7.17, the close, is built** ([its plan](wp7.17-the-close.md);
  [the rulings](../../../specification/history/wp7.17-the-close.md), RUL-7.17-1 to RUL-7.17-5): ClyA-AS at 27
  points beside the paper and the measurements (BC8), all converged, the record `docs/project/paper-comparison.json`;
  the five frozen points on the program's own outline refused (REV-7.17-1); REV-7.12-1 and REV-7.18-3 fixed, the five
  other items placed; the *End-of-phase report* written, two speed-up costs carried (REV-7.17-2). The paper's data is
  read from the author's two repositories, never committed.
- **Next:** `/np-ship phase 7` on Sonnet 5.5 at medium effort: the review is recorded; REV-7.17-1 and REV-7.17-2 put
  to the author, the fold, `CITATION.cff`, the three platforms and QR-07's whole solve; its merge takes `v0.8.0`.
