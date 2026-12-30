# Phase 12: where the stream stands

**Status: WP12.01 planned and reviewed, 30 December 2026, its merge waited for; nothing is built.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 12's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The first package brings the water to rest. With no voltage, the classical model must hold the water
still; in ClyA it moves at up to 5.6 millimetres a second beside the charged wall. The plan names the likely cause, a
pressure drawn too coarsely, and the likely repair, which keeps the pore's shape. It sets the limit for *at rest* before
any run, and a test holds it. Every model also adds up its equations one step more precisely, as you ruled.

**Cost.** About 2 sessions, 8 agent hours and 12 times you act, and a few machine hours. A solve may take up to about a
tenth longer.

**What could go wrong.** The repair may miss the limit by a little, or stir the water between reservoirs of unequal
salt, or the cause may be another one. In each case the build stops and shows you the numbers.

**Your call.** The merge of the package's plan. During the build, the approval of the stored check numbers that move, old
beside new.

## Position

- **Phase 12** ([the plan](phase-12-validation-of-the-published-model.md); [RUL-P12.1-1 to
  RUL-P12.1-12](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), `v0.10`.
- **Merged:** none.
- **Planned:** [WP12.01](wp12.01-the-water-at-rest.md), the water at rest ([RUL-12.01-1 and
  RUL-12.01-2](../../../specification/history/wp12.01-the-water-at-rest.md)).
- **Next:** once the author has merged the plan's pull request, `/np-implement wp 12.01`. The plan's review is
  [`wp12.01`](../../code_reviews/wp12.01.md).
- **From another stream:** nothing is waited for. Phase 15's trust summary shows a run's class once WP12.06 has merged.
- **Waiting on the author:** one session on the computer that holds the charge frames, for WP12.02, and one for WP12.04;
  before WP12.05, the two salts of a PlyAB measurement.
