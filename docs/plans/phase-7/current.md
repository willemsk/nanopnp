# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 built and reviewed twice, its pull request ready once its Linux runs pass; macOS and Windows are parked for the nightly run (RUL-7.01-6).**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The first package of Phase 7 is built. The program now needs Python 3.12 or newer; a user on
3.11 stays on version 0.7. Every library it uses is at its newest release, none held back, and the oldest version
of each that it accepts is the one it was tested on. The new solver library moved all thirteen stored reference
runs; each was recorded again, the largest move about one part in ten thousand, within the tenth of a percent you
allowed. The test pipeline runs nine combinations of platform and Python before a release (for this package, macOS and Windows run after the merge, not before it), and the guide for
contributors says how to update a library.

**Cost.** So far one carried session, about 3.7 agent hours and 4 times you acted, all at the plan; then
one full run, whose macOS and Windows legs the nightly run now takes.

**What could go wrong.** One stored run now holds a single mesh: on macOS or Windows its mesh may differ, which the
three-platform run shows and the review records again. An updated library may fail on macOS or Windows; the nightly run
after the merge shows it, and any fix comes in a later commit.

**Your call.** None now: the review is done and left nothing for you. You parked the macOS and Windows runs for the nightly one; the pull request is ready when its Linux runs pass.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9), `v0.8`: WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **WP7.01, Python 3.12, the CI pipeline and the dependencies, is built**
  ([its plan](wp7.01-python-312-ci-and-dependencies.md);
  [the rulings](../../../specification/history/wp7.01-python-312-ci-and-dependencies.md), RUL-7.01-1 to
  RUL-7.01-4, RUL-7.01-6), its items 1 to 9 ticked and its pull request, [#684](https://github.com/willemsk/nanopnp/pull/684), open
  (D9). Every update taken, none held; the thirteen walks re-pinned at NGSolve
  6.2.2608, the largest drift 1.179 × 10⁻⁴ (`2wcd-charged`) against 10⁻³. The reviews left no item; the region is rounded to a 1e-9 nm grid (RUL-7.01-5) and `2wcd-charged` is re-pinned. Item 10, the full run's Linux legs, is the ship's; macOS and Windows run
  after the merge and nightly (RUL-7.01-6). Its merge takes `v0.8.0-alpha.1`.
- **Next:** `/np-ship wp 7.01` on Sonnet 5.5 at medium effort, which under `/np-carry` is its ship step: the
  full run: `ci.yml` dispatched with `full: true` on the head, the draft lifted when its Linux legs pass. **By
  scope after it:** `/np-plan wp 7.02`, the error base.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
