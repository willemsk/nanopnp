# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.10 and WP7.18 merged, WP7.11 planned, its plan awaiting
its merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: a finished run can be exported, its solved fields in a format
other programs open and the case file it was run from, each ion's current density among the fields and a
third-order run in a file that holds it exactly. Each run states how much of each ion's current its map shows
entering the pore's wall, a tenth on the charged example. Three numerical limits and three doubted statements get
their written reasons. No stored number moves.

**Cost.** The plan's merge; then the build and the ship, one carried session of three to four agent hours, and ten
minutes of yours opening three files in ParaView.

**What could go wrong.** An exported file could differ from what the program reads: a test reads every field back.
A measurement could miss the mark the plan sets: that stops the package and comes to you.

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
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.04-1 and REV-7.05-1 stay open for WP7.11,
  REV-7.08-1 and REV-7.18-1 for Phase 8, REV-7.09-1 for Phase 12, and REV-7.18-3 is open.
- **WP7.10, unequal reservoirs, is merged** ([its plan](wp7.10-unequal-reservoirs.md);
  [the rulings](../../../specification/history/wp7.10-unequal-reservoirs.md), RUL-7.10-1 to RUL-7.10-3):
  `electrolyte.trans_concentration_M`, a deviation, off; Ag/AgCl electrodes (PHY-09's NOTE); the ladder's trans ramp
  (NUM-18's NOTE); `reversal_potential`, `reversal_crossing` and `slope_conductance` (NUM-27's NOTEs); VER-95.
- **WP7.11, the tolerances argued and the exports, is planned** ([its plan](wp7.11-the-tolerances-argued-and-the-exports.md);
  [the rulings](../../../specification/history/wp7.11-the-tolerances-argued-and-the-exports.md), RUL-7.11-1 to
  RUL-7.11-3): `nanopnp export` and `RunData.export` (FR-28); a third-order export as VTU (IF-07); `wall_current_A`
  (§3.1's NOTE); VER-96, VER-97; the author opens three files in ParaView after the build (REV-285).
- **Next:** the author merges the plan's pull request; then WP7.11's build.
- **Waiting on the author, later:** the paper's figure data (the close).
