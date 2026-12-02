# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.03 merged, WP7.04 reviewed and on its pull request for CI and the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The fourth package is built and reviewed. A map, a cut line, a probe and a difference of two runs show the
solved field itself at every point, where they read along straight lines between a cell's stored points. On a
test pore the read now matches the solver to fifteen digits, where before it missed by a quarter of a percent. A
run solved with third-order elements is kept at ten points per cell and read exactly too, as you ruled. The
workbench's file of fields is written by the library, in the run's folder, under a new format name; an old one
is written again when the run is opened. No current, conductance or stored number moves.

**Cost.** One carried session, about 1.5 agent hours so far; your touch is the package's merge. A third-order
run's file of fields is about twice as large. Reading a million points takes about a second.

**What could go wrong.** Between stored points a concentration can read below zero where the solver's curve
dips; it is shown as it is. A third-order run exported for other viewers stays exact at six points per cell
only; an open item gives that to the exports package.

**Your call.** None now: the merge.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.03 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md)), WP7.03
  tagged `v0.8.0-alpha.3`.
- **WP7.04, the fields, is reviewed** ([its plan](wp7.04-the-fields.md);
  [the ruling](../../../specification/history/wp7.04-the-fields.md), RUL-7.04-1): VER-91 passes in Tiers 1 and 2,
  REV-270 is fixed, REV-7.04-1 stays open for WP7.11.
- **Next:** merge PR #692 (the repository tags it). **By scope after it:**
  `/np-plan wp 7.05`, the definitions, which read on WP7.04's located points.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
