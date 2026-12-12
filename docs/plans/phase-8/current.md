# Phase 8: where the stream stands

**Status: planned on 4 December 2026 and amended on 5 and 6 December; WP8.01 to WP8.10 delivered; the rebuild
planned as WP8.03 to WP8.19; WP8.10's pull request waits on CI and the merge.** Navigation; `SPECIFICATION.md` governs; an unmerged
branch is not shipped. Only Phase 8's packages edit this page (§8.4.4); its word target is in the *Handoff Rules* of [the streams'
page](../current.md).

## In brief

**What changes.** Study, the fifth suite of the new workbench, is built and reviewed: Overview, Study setup, Sweep and
Runs under a study, the study drawn as a graph of buttons, every run listed once and a running run followed, and a
plus at the head of Studies makes a study. The next package plans the results file.

**Cost.** Planning is one session; the build, a carried session.

**What could go wrong.** Nothing waits on you but CI and the merge: the two review items you pulled in are fixed, a
run's place one count in its queue line and in Runs, and a run that ended with no record its own row (RUL-8.10-6);
the review of that fix's finding left to you is fixed, a sweep's point a row of Runs of its own (RUL-8.10-7).

**Your call.** Merge WP8.10's pull request once CI is green.
*Recommendation:* merge.

## Position

- **Phase 8** ([the plan](phase-8-the-workbench-rebuilt.md); its rulings,
  [RUL-P8.1](../../../specification/history/phase-8.1-phase-8-opened-and-the-kits-trial.md),
  [RUL-P8.2](../../../specification/history/phase-8.2-the-kit-ruled-before-its-trial.md) and
  [RUL-P8.3](../../../specification/history/phase-8.3-the-rebuild-planned.md)), `v0.9`. The trial is delivered and
  ruled (WP8.01, WP8.02).
- **Merged:** [WP8.03](wp8.03-the-ground.md), [WP8.04](wp8.04-the-frame.md),
  [WP8.05](wp8.05-the-shared-views.md), [WP8.06](wp8.06-physics.md), [WP8.07](wp8.07-continuum.md) and
  [WP8.08](wp8.08-molecular.md) and [WP8.09](wp8.09-meso.md), the last as `v0.9.0-alpha.7`: VER-101 to VER-107 pass; WP8.10 follows its merge. Open: REV-8.06-1 to
  REV-8.06-3 and REV-8.07-1 (WP8.16), REV-8.07-2 (a lock over the queue's polls), REV-8.08-1 and REV-8.08-3
  (WP8.17), REV-8.09-1 (WP8.12), REV-274's points 1, 3 and 5 (WP8.14, WP8.16), REV-8.05-2 (Phase 10).
- **WP8.10, Study and the runs, is delivered** ([its plan](wp8.10-study-and-the-runs.md);
  [RUL-8.10-1 to RUL-8.10-7](../../../specification/history/wp8.10-study-and-the-runs.md)): VER-108 passes; its
  digest ruled; [the review](../../code_reviews/wp8.10.md) fixed seven findings, and the two left to the author,
  REV-8.10-3 and REV-8.10-4, are fixed on RUL-8.10-6, and [the review of that fix](../../code_reviews/wp8.10-2.md)'s
  finding left to the author on RUL-8.10-7. Open: REV-8.10-2 (WP8.16).
- **Next:** plan WP8.11, the results file, `/np-plan`, once the pull request merges.
- **Waiting on the author:** CI and the merge of WP8.10's pull request.
