# Phase 7: where the stream stands

**Status: planned, 30 November 2026; WP7.01 planned, 1 December, its plan waiting for the author's merge; no package built.** Navigation; `SPECIFICATION.md` governs; an unmerged
branch is not shipped. Only Phase 7's packages edit this page (§8.4.4); its word target is in the *Handoff Rules*
of [the streams' page](../current.md).

## In brief

**What changes.** The first package of Phase 7 is planned. It raises the minimum Python version to 3.12, moves
every library the program uses to its newest release, the solver library among them, raises the oldest version
of each that the program accepts to the tested one, and reviews the test pipeline job by job. A rule now stands
for every later update: when one moves any of the thirteen stored reference runs, its numbers are recorded again
if each stays within a tenth of a percent of its old value, and the pull request lists what moved.

**Cost.** One carried session, 1 to 4 agent hours and 6 times you act; one run on the three platforms before the
merge, about 10 machine hours and 1 h 45 min of waiting.

**What could go wrong.** The new solver library moves the stored runs at round-off: three were measured at one
part in ten trillion, and ten are not yet measured. A run that moves by more than a tenth of a percent keeps
its library at the old version and comes to you. An update may break macOS or Windows: the three-platform run
shows it before the merge.

**Your call.** Merge the plan's pull request? *Recommendation:* yes; it holds your four rulings, and the build
starts from the merge.

## Position

- **Phase 7 planned** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9): WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **Reviewed** ([the report](../../code_reviews/pr664.md)): nine findings, each fixed.
- **WP7.01, Python 3.12, the CI pipeline and the dependencies: planned**
  ([its plan](wp7.01-python-312-ci-and-dependencies.md);
  [the rulings](../../../specification/history/wp7.01-python-312-ci-and-dependencies.md), RUL-7.01-1 to
  RUL-7.01-4), carried by `/np-carry wp 7.01`. The author ruled four points: every update is taken; a stored
  number that an update moves is recorded again within 10⁻³ of its pin, a standing rule of VER-62; each declared
  minimum rises to the tested version; one full run on the three platforms before the merge. The Phase 7 plan's
  WP7.01 entry is amended to them ([the record](phase-7-record.md)).
- **Next:** the author's merge of the plan's pull request, which approves it; its self-check is run, and
  `/np-plan wp 7.01 review` repeats it on request. Then the build, `/np-implement wp 7.01`, from `main`.
- **Live for the build:** no other stream is open; the package waits on nothing. Its two `RUN`s and the
  recording tree are in the plan's *Implementation details*.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
