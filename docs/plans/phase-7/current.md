# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.10 and WP7.18 merged, WP7.11 reviewed and
awaiting its merge (tagged `v0.8.0-alpha.12`).**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is built: one command exports a finished run, its solved fields in a format
other programs open, each ion's current among them, and the case file it was run from; a third-order run's file
holds its fields exactly. Each run states how much of each ion's current its map shows entering the pore's wall,
where the model has none: a tenth for sodium on the charged example, a quarter of that on a finer wall mesh. Three
numerical limits and three doubted statements have their written reasons, and the density grid's question is
measured: on a finer grid the hydrogens it was doubted for move the pore's outline by about half the tolerance
it is drawn to. No stored number moves.

**Cost.** The review and the merge, and ten minutes of yours opening three exported files in ParaView.

**What could go wrong.** The review could find a fault in the export or the wall's measure: the ship fixes it, and
a test reads every exported field back, value for value.

**Your call.** Open the three files in ParaView, then the pull request's merge, after its review.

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
  `electrolyte.trans_concentration_M`, a deviation, off; Ag/AgCl electrodes (PHY-09's NOTE); the ladder's trans ramp
  (NUM-18's NOTE); `reversal_potential`, `reversal_crossing` and `slope_conductance` (NUM-27's NOTEs); VER-95.
- **WP7.11, the tolerances argued and the exports, is built** ([its plan](wp7.11-the-tolerances-argued-and-the-exports.md);
  [the rulings](../../../specification/history/wp7.11-the-tolerances-argued-and-the-exports.md), RUL-7.11-1 to
  RUL-7.11-3): `nanopnp export` and `RunData.export` (FR-28); a third-order export as VTU (IF-07); `wall_current_A`
  (§3.1's NOTE); NUM-16's and NUM-08's tolerances argued; VER-96, VER-97; REV-285 stays `accepted` until the author
  opens three files in ParaView (RUL-7.11-3).
- **Next:** the author opens the three files and merges WP7.11's pull request (tagged `v0.8.0-alpha.12`); then WP7.12's plan.
- **Waiting on the author, later:** the paper's figure data (the close).
