# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 to WP7.06 and WP7.18 merged, WP7.07 built and reviewed with REV-7.18-2 pulled in, awaiting the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package is built: four tidy-ups inside the library before the workbench is rebuilt on
it. The project interface is a small project with six named parts, and a script calls a part where it called the
project; the release notes list every old call beside its new one. Each step of the pipeline takes what it needs
from the walk and no longer rebuilds an earlier step itself. The ten lists of things a case can name share one
shape. Code that nothing read is gone. No number, run record or screen changes; a field given a name a number of
the run's record holds, such as `bias`, is refused before the run. An extension declares interface 0, and a stage
of one's own saves its results under `v0.8`.

**Cost.** The review is done; your touch is the package's merge.

**What could go wrong.** A restructure could move a number: the stored runs are compared at 10⁻⁸ on every push, and
the review reads the moves again. A renamed call fails at once and by name.

**Your call.** The merge, once CI is green.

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
  REV-7.18-1 for Phase 8, REV-7.18-2 is fixed by WP7.07, and REV-7.18-3 is open.
- **WP7.07, the library's shape, is built and reviewed** on its pull request ([its plan](wp7.07-the-librarys-shape.md);
  [the rulings](../../../specification/history/wp7.07-the-librarys-shape.md), RUL-7.07-1 to RUL-7.07-4): `Project`'s six parts, no
  stage building its upstream, one registry shape, the dead code gone; MOD-08 is fixed. Its item 10, pulled in,
  reserves the record's numbers from `physics.names` (REV-7.18-2) and renumbers the extension interface 0 and a stage
  of one's own's schema v0.8.
- **Next:** the author merges WP7.07's pull request; the repository tags the merge (the next alpha of the open
  series, as the package adds `changelog.d/wp7.07.md`). **By scope after it:**
  `/np-plan wp 7.08`, the entry points.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
