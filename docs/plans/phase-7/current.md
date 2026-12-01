# Phase 7: where the stream stands

**Status: planned, 30 November 2026, and reviewed, 1 December; WP7.01's plan drafted, no package built.** Navigation; `SPECIFICATION.md` governs; an unmerged
branch is not shipped. Only Phase 7's packages edit this page (§8.4.4); its word target is in the *Handoff Rules*
of [the streams' page](../current.md).

## In brief

**What changes.** Phase 7 is planned: sixteen small packages and a close rebuild the library's foundations and
release them as version 0.8. Users get clearer refusals, fields read exactly, two equations brought in line with the
written model, reservoirs of unequal concentration, exported fields, a page of proofs for each term, an error bar
from finer meshes, three more ways for an outside package to extend the program and a faster solve. Python 3.11 is
dropped. The first package raises the minimum Python version, reviews the test pipeline and updates the
dependencies.

**Cost.** About 20 sessions, 35 to 70 agent hours and 100 times you act, mostly merges; three to five machine hours
for the comparison with the paper at the close.

**What could go wrong.** A restructure or a dependency update could move a stored number: thirteen stored runs are
compared after every package, and an update that moves one is not taken. A missed pass mark stops its package
before the merge and comes to you.

**Your call.** Merge the plan's pull request, now reviewed? *Recommendation:* yes; the first package is planned
only once it is merged.

## Position

- **Phase 7 planned** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9): WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **Reviewed** ([the report](../../code_reviews/pr664.md)): nine findings, each fixed.
- **WP7.01, Python 3.12, the CI pipeline and the dependencies: its plan is drafted**
  ([the draft](wp7.01-python-312-ci-and-dependencies.md)), carried by `/np-carry wp 7.01`. The author ruled three
  points ([the rulings](../../../specification/history/wp7.01-python-312-ci-and-dependencies.md), RUL-7.01-1 to
  RUL-7.01-3): every update is taken, the solver library's among them, with a report of how the stored numbers
  moved; each declared minimum rises to the tested version; the package is run once on the three platforms before
  its merge. The first answer asked for a rule for later updates, which is put to the author.
- **Next:** the author's answer on that rule; then the plan is finished, reviewed and opened as its pull request.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
