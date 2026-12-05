# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.13 and WP7.18 merged, WP7.14 reviewed and awaiting its
merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The package that rewords the program's messages is built and reviewed: every message outside the
workbench, its help text among them, is now short, plain sentences that say what is wrong, the rule and what to do.
A check on every push holds the countable parts of that style from now on. No result, exit status or stored file
moves. The review fixed seven findings and left two to you.

**Cost.** The wait for the automatic checks, in the same carried session.

**What could go wrong.** A script that reads a message's words breaks: the change notes say so.

**Your call.** The merge. Two open items may be pulled in first: REV-7.14-1 (the check does not read the gate
classes' keyword texts) and REV-7.14-2 (the geometry gates' messages run to 30 to 50 words, over the 25-word limit).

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
- **WP7.11, the tolerances argued and the exports, is merged** ([its plan](wp7.11-the-tolerances-argued-and-the-exports.md);
  [the rulings](../../../specification/history/wp7.11-the-tolerances-argued-and-the-exports.md), RUL-7.11-1 to
  RUL-7.11-4): `nanopnp export` and `RunData.export` (FR-28); a third-order export as VTU (IF-07); `wall_current_A`
  (§3.1's NOTE); NUM-16's and NUM-08's tolerances argued; VER-96, VER-97; REV-285 is `fixed` on a headless
  ParaView 5.13.3's reading of the exports (RUL-7.11-4).
- **WP7.12, the verification ledger, is merged and tagged (the next alpha of `v0.8.0`)** ([its plan](wp7.12-the-verification-ledger.md);
  [the rulings](../../../specification/history/wp7.12-the-verification-ledger.md), RUL-7.12-1 to RUL-7.12-3):
  `tests/data/ledger.json` compared on each push and the ledger's page (FR-45); VER-18 for NUM-04, VER-98 for
  PHY-23's terms, the concentrations at second order, VER-99 for the corrections; REV-6.17-2 is `fixed`; REV-7.12-1 is open.
- **WP7.13, the mesh-error estimate, is merged and tagged (the next alpha of `v0.8.0`)** ([its plan](wp7.13-the-mesh-error-estimate.md);
  [the rulings](../../../specification/history/wp7.13-the-mesh-error-estimate.md), RUL-7.13-1, RUL-7.13-2):
  `nanopnp mesh-error` and the sweep's `mesh_error` (FR-46; NUM-32's NOTE); VER-100 on VER-14, VER-18, an exact
  current and VER-17's pore; REV-286 is `fixed`.
- **WP7.14, the refusals reworded, is reviewed and waits for its merge (the next alpha of `v0.8.0`)** ([its plan](wp7.14-the-refusals-reworded.md);
  [the rulings](../../../specification/history/wp7.14-the-refusals-reworded.md), RUL-7.14-1 to RUL-7.14-3):
  every message outside the workbench and the help text in FR-35's plain style, a clause's code in brackets;
  VER-88 (e) on every push; REV-254 is `fixed`; REV-7.14-1 and REV-7.14-2 are open. Built in two lanes.
- **Next:** the author merges WP7.14; then WP7.15.
- **Waiting on the author, later:** the paper's figure data (the close).
