# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.07 and WP7.18 merged, WP7.08 planned, its plan awaiting the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: an installed package can add a pore shape, as the wall's outline or
as the whole drawing, a charge form written in the case, and a step of the pipeline. A case names the shape and
writes its numbers beside it, so a cone runs from a case file. Each run records the packages it used, and a
reproduction says when one has changed. Cylinder cases and their numbers do not change.

**Cost.** The plan is written; your touch is its merge. The build: one or two carried sessions, eight to twelve
agent hours, and the package's merge.

**What could go wrong.** A shape drawn wrongly could still run: an outline that crosses itself is refused, and a
test solves a cone handed over each way against its formula. A cylinder's stored results could be lost: a test
holds their identifiers.

**Your call.** The plan's merge.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.07 and WP7.18 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md),
  [WP7.06](wp7.06-the-shells-numbers-into-the-library.md), [WP7.07](wp7.07-the-librarys-shape.md),
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.04-1 and REV-7.05-1 stay open for WP7.11,
  REV-7.18-1 for Phase 8, and REV-7.18-3 is open.
- **WP7.08, the entry points, is planned** ([its plan](wp7.08-the-entry-points.md);
  [the rulings](../../../specification/history/wp7.08-the-entry-points.md), RUL-7.08-1 to RUL-7.08-4): a pore
  shape through either of two doors, its numbers keys of the pore; a charge form at `inputs.charge.form`; an
  installed stage; the extensions a reproduction compares; VER-94. It depends on WP7.07, merged, and fixes
  REV-6.17-1 and REV-6.17-3.
- **Next:** `/np-plan wp 7.08 review`, then the author merges the plan's pull request, `docs: plan WP7.08: The
  entry points`; then `/np-implement wp 7.08` from `main`.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); the paper's figure data (the close).
