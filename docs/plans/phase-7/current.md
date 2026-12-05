# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.15 and WP7.18 merged, WP7.16 reviewed and awaiting its
merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The speed-up is built and reviewed. A solve builds its equations on every core and keeps its solver's analysis
between steps: a tube of sixteen thousand cells solves in two and a half minutes where it took four. The requirement
on a large solve now reads 2,000 s and 9.6 GiB on the development machine, from a timed run of a million unknowns;
Intel's solver did the same solve in about half the time, with a quarter more memory, and stays an option.

**Cost.** One carried session and its review; the merge remains.

**What could go wrong.** No stored number moved. One small cost on the 2WCD example, reducing its density map, stays
over its limit and is the close's to place (REV-7.16-1), as is the deposit's memory growing with the cores (REV-7.16-2).

**Your call.** The package's merge; REV-7.16-2, a cap on stage 2's threads, needs a memory budget only you can choose.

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
- **WP7.12 to WP7.15 are merged and tagged (alphas of `v0.8.0`)**: [the ledger](wp7.12-the-verification-ledger.md)
  (FR-45; REV-7.12-1 open), [the mesh-error estimate](wp7.13-the-mesh-error-estimate.md) (FR-46),
  [the refusals reworded](wp7.14-the-refusals-reworded.md) (FR-35) and
  [the continuation trial](wp7.15-the-continuation-trial.md), whose miss leaves NUM-18's ladder standing
  (REV-7.15-1 to REV-7.15-3 open).
- **WP7.16, the speed-up, is built** ([its plan](wp7.16-the-speed-up.md);
  [the rulings](../../../specification/history/wp7.16-the-speed-up.md), RUL-7.16-1 to RUL-7.16-5): the assembly on
  every core with the BLAS held to one thread, the held factorisation, QR-07's 2,000 s and 9.6 GiB, PARDISO measured
  (REV-281 fixed); REV-7.16-1 and REV-7.16-2 open.
- **Next:** the author merges WP7.16 (an alpha of `v0.8.0` follows from its changelog note); then WP7.17, the close, places REV-7.16-1 and REV-7.16-2.
- **Waiting on the author, later:** the paper's figure data (the close).
