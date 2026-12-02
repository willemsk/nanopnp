# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.03 merged, WP7.04 planned and awaiting the plan's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The fourth package is planned. A map, a cut line, a probe and a difference of two runs will show
the solved field itself at every point, where today they read along straight lines between a cell's stored
points. As you ruled, a run solved with third-order elements is kept at ten points per cell and read exactly too,
so every view works at every order. The workbench's file of fields is written by the library under a new format
name; an old one is written again. No current, conductance or stored number moves.

**Cost.** One carried session, 4 to 7 agent hours; your touches are the plan's merge and the package's. A
third-order run's file of fields is about twice as large.

**What could go wrong.** A wrong weight would show a slightly wrong map: a test reads known curves back to twelve
digits at every order. Between stored points a concentration can read below zero where the solver's curve dips;
it is shown as it is. A third-order run exported for other viewers stays exact at six points per cell only; an
open item gives that to the exports package.

**Your call.** Merge the plan's pull request to approve it.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9), `v0.8`: WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **WP7.01 to WP7.03 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md)), WP7.03
  tagged `v0.8.0-alpha.3`.
- **WP7.04, the fields, is planned** ([its plan](wp7.04-the-fields.md);
  [the ruling](../../../specification/history/wp7.04-the-fields.md), RUL-7.04-1); §3.1's NOTE on a field read
  between its nodes and §5.3.3's NOTE on the solved-fields file written, IF-07's NOTE amended, VER-91 born,
  REV-7.04-1 opened for WP7.11. It depends on WP7.03 alone.
- **Next:** the author merges the plan's pull request, `docs: plan WP7.04: The fields`; then `/np-carry wp 7.04`
  builds it from `main`. **By scope after it:** `/np-plan wp 7.05`, the definitions.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
