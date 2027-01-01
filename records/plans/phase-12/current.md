# Phase 12: where the stream stands

**Status: WP12.03 built, 1 January 2027; its review and its merge are waited for. WP12.01 and WP12.02 are merged.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 12's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package solves ClyA on the outline that the program draws itself, where so far it used the
paper's. It also takes the salts that the program refuses, 5 M and most of 4 M, on finer meshes, and asks you what to do
with those that stay refused.

**Cost.** The phase as a whole is about 14 sessions, 71 agent hours and 93 times you act. The package is the phase's
largest, and its own plan will give its share.

**What could go wrong.** The finer meshes may not help at 5 M, and then the range of salts that we promise, or our limit
on how densely ions pack, has to change. One part needs the computer that holds your trajectory. The package before it
found that 143 of 1,676 comparisons with your paper miss their limits. You accepted them on record, and no run has
tested the likely cause, the fixed charge. If that cause is a fault of ours, the release carries it.

**Your call.** The merge of the third package, once it is reviewed. For the one after, nothing yet.

## Position

- **Phase 12** ([the plan](phase-12-validation-of-the-published-model.md); [RUL-P12.1-1 to
  RUL-P12.1-12](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), `v0.11`.
- **Merged:** [WP12.01](wp12.01-the-water-at-rest.md), the water at rest (VER-138; [RUL-12.01-1 to
  RUL-12.01-11](../../../specification/history/wp12.01-the-water-at-rest.md)), as #1226; and
  [WP12.02](wp12.02-the-pores-averages-and-the-reference-files.md), the pore's averages and the reference files (FR-61,
  VER-154 to VER-157; [RUL-12.02-1 to
  RUL-12.02-7](../../../specification/history/wp12.02-the-pores-averages-and-the-reference-files.md)), as #1251.
- **Built:** [WP12.03](wp12.03-clya-as-against-the-paper-and-the-measurements.md), ClyA-AS against the paper and the
  measurements (VER-158; [RUL-12.03-1 to
  RUL-12.03-6](../../../specification/history/wp12.03-clya-as-against-the-paper-and-the-measurements.md)).
- **Next:** `/np-ship wp 12.03`. After its merge, `/np-plan wp 12.04`.
- **From another stream:** nothing is waited for. Phase 15's trust summary shows a run's class once WP12.06 has merged.
- **Waiting on the author:** for WP12.04, one session on the computer that holds the trajectory; before WP12.05, the two
  salts of a PlyAB measurement.
