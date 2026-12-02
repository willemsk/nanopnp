# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 and WP7.02 merged, WP7.03 planned and awaiting the plan's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The third package is planned. A run's record, the small file that lists a run's stages, results
and numbers, gets one definition and one reader, and the units of every quantity move into one catalogue. After the
update a project opens with its models and studies, and each study shows no runs until it is run again, as you
ruled before; as you ruled now, a clean-up of the store and an export treat those old runs as absent too. No
number, label or screen changes otherwise.

**Cost.** One carried session, 4 to 7 agent hours; your touches are the plan's merge and the package's.

**What could go wrong.** A place that still reads the file by itself would show an old run half-read, and a wrong
unit factor would show a number a thousand times off: a new check catches each. A clean-up after the update
removes an old run's stored results unless its study is run again first; the change list says so.

**Your call.** Merge the plan's pull request to approve it.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9), `v0.8`: WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **WP7.01 and WP7.02 are merged** ([WP7.01](wp7.01-python-312-ci-and-dependencies.md),
  [WP7.02](wp7.02-the-error-base.md)).
- **WP7.03, the run record and the quantity catalogue, is planned**
  ([its plan](wp7.03-the-run-record-and-the-quantity-catalogue.md);
  [the ruling](../../../specification/history/wp7.03-the-run-record-and-the-quantity-catalogue.md), RUL-7.03-1);
  §5.3.2's clean-up NOTE, §5.3.5 and IF-02's NOTE on reading amended, §5.3.3's NOTE on the run record, VER-89 and
  VER-90 born. It depends on WP7.02 alone.
- **Next:** the author merges the plan's pull request, `docs: plan WP7.03: The run record and the quantity
  catalogue`; then `/np-carry wp 7.03` builds it from `main`. **By scope after it:** `/np-plan wp 7.04`, the
  fields.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
