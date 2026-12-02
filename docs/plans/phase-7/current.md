# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 and WP7.02 merged, WP7.03 built and waiting for its review.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The third package is built. A run's record, the small file that lists a run's stages, results and
numbers, has one definition and one reader, and the record a version before this one wrote is refused, as you
ruled: after the update a project opens with its models and studies, and each study shows no runs until it is run
again. A clean-up of the store and an export treat those old runs as absent too. The units of every quantity, five
tables before, are one catalogue that each screen, figure and check reads. No number, label or screen changes
otherwise.

**Cost.** The review and the continuous checks remain, then your merge.

**What could go wrong.** A place that still read the file by itself would show an old run half-read; a new check
finds none and fails on any that comes. A wrong unit factor would show a number a thousand times off; each factor is
checked against the unit library's own. A clean-up after the update removes an old run's stored results unless its
study is run again first; the change list says so.

**Your call.** None now: merge the package's pull request once its review is done.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9), `v0.8`: WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **WP7.01 and WP7.02 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md)).
- **WP7.03, the run record and the quantity catalogue, is built**
  ([its plan](wp7.03-the-run-record-and-the-quantity-catalogue.md);
  [the ruling](../../../specification/history/wp7.03-the-run-record-and-the-quantity-catalogue.md), RUL-7.03-1),
  its pull request open; VER-89 and VER-90 tested in Tier 1.
- **Next:** `/np-ship wp 7.03` on Sonnet 5.5 at medium effort, which under `/np-carry` is its ship step. **By scope
  after it:** `/np-plan wp 7.04`, the fields.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
