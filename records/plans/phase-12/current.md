# Phase 12: where the stream stands

**Status: WP12.03 is planned, 1 January 2027; its plan is reviewed and waits for the author's merge.
WP12.01 and WP12.02 are merged.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 12's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package compares the program with your paper and with every current you measured. It fixes how
close a match must be first, from our own runs alone. The classical model and the three models with one correction left
out are compared too. The salts and voltages where your measurements agree become the validated range. A small check then
runs on GitHub every night, and the whole set before each release.

**Cost.** The package takes about 3 sessions, 11 agent hours and 15 times you act, of the phase's 14, 71 and 93, and
about 40 machine hours on GitHub, which are free.

**What could go wrong.** The current may miss its mark: in December it stood up to 1.2 % from your paper's. That stops
the work, holds the release and comes to you with the evidence. The highest salts may not solve, and then go to the
next package. A missed measured current only narrows the range called validated.

**Your call.** Will you merge the plan? During the work: if a mark is missed, what follows.

## Position

- **Phase 12** ([the plan](phase-12-validation-of-the-published-model.md); [RUL-P12.1-1 to
  RUL-P12.1-12](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), `v0.11`.
- **Merged:** [WP12.01](wp12.01-the-water-at-rest.md), the water at rest (VER-138; [RUL-12.01-1 to
  RUL-12.01-11](../../../specification/history/wp12.01-the-water-at-rest.md)), as #1226; and
  [WP12.02](wp12.02-the-pores-averages-and-the-reference-files.md), the pore's averages and the reference files (FR-61,
  VER-154 to VER-157; [RUL-12.02-1 to
  RUL-12.02-7](../../../specification/history/wp12.02-the-pores-averages-and-the-reference-files.md)), as #1251.
- **Planned:** [WP12.03](wp12.03-clya-as-against-the-paper-and-the-measurements.md) (VER-158; [RUL-12.03-1 to
  RUL-12.03-4](../../../specification/history/wp12.03-clya-as-against-the-paper-and-the-measurements.md)).
- **Next:** `/np-implement wp 12.03`, once the plan is merged.
- **From another stream:** nothing is waited for. Phase 15's trust summary shows a run's class once WP12.06 has merged.
- **Waiting on the author:** the merge of WP12.03's plan; for WP12.04, one session on the computer that holds the
  trajectory; before WP12.05, the two salts of a PlyAB measurement.
