# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.06 and WP7.18 merged, WP7.07 planned, its plan on its pull request for the merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is planned: four tidy-ups inside the library before the workbench is rebuilt on
it. The project interface, one class with forty-nine operations, becomes a small project with six named parts, and
a script calls a part where it called the project. Each step of the pipeline takes what it needs from the walk and
no longer rebuilds an earlier step itself. The ten lists of things a case can name get one shape. Code that nothing
reads goes. No number, case file, run record or screen changes.

**Cost.** One or two carried sessions, six to ten agent hours; your touches are the plan's merge and the package's.

**What could go wrong.** A restructure could move a number: the stored runs are compared as after every package. A
renamed call fails at once and by name, and the release notes list every rename.

**Your call.** Nothing is open: you ruled that the project splits into named parts and that the old calls go at
once. Merge the plan.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9;
  [the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md),
  RUL-P7.2-1), `v0.8`: WP7.01 to WP7.16, WP7.18 after WP7.05, and the close, WP7.17, each carried.
- **WP7.01 to WP7.06 and WP7.18 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md), [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md),
  [WP7.04](wp7.04-the-fields.md), [WP7.05](wp7.05-the-definitions.md),
  [WP7.06](wp7.06-the-shells-numbers-into-the-library.md),
  [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md)); REV-7.04-1 and REV-7.05-1 stay open for WP7.11,
  REV-7.18-1 for Phase 8, and REV-7.18-2 and REV-7.18-3 are open.
- **WP7.07, the library's shape, is planned** ([its plan](wp7.07-the-librarys-shape.md);
  [the ruling](../../../specification/history/wp7.07-the-librarys-shape.md), RUL-7.07-1): `Project` splits into six
  named parts and the old calls go; the plan amends no clause, and the build moves the specification's pointers.
  It depends on WP7.02 and WP7.06, both merged.
- **Next:** `/np-plan wp 7.07 review`, the plan's self-check, then the author merges the plan; then
  `/np-carry wp 7.07` builds it from `main`. **By scope after it:** `/np-plan wp 7.08`, the entry points.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
