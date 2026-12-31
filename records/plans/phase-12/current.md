# Phase 12: where the stream stands

**Status: WP12.01 and WP12.02 are merged. WP12.03 is next.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 12's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package compares the program with your paper and with your measured currents. It first fixes
how close a match must be, from a few points, and only then solves the others. The classical model and the three models
with one correction left out are compared too. A smaller check then runs on GitHub every night, from the files that are
now in the repository.

**Cost.** The phase as a whole is about 14 sessions, 71 agent hours and 93 times you act. The package's own plan will
give its share.

**What could go wrong.** The match may miss its mark, which holds the release and comes to you. A measured current may
be missed, which narrows the range called validated and holds nothing. One solve at full size takes about ten minutes or
more, so the nightly check must stay small.

**Your call.** Nothing yet. The next package's plan will bring its questions.

## Position

- **Phase 12** ([the plan](phase-12-validation-of-the-published-model.md); [RUL-P12.1-1 to
  RUL-P12.1-12](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), `v0.10`.
- **Merged:** [WP12.01](wp12.01-the-water-at-rest.md), the water at rest (VER-138; [RUL-12.01-1 to
  RUL-12.01-11](../../../specification/history/wp12.01-the-water-at-rest.md)), as #1226; and
  [WP12.02](wp12.02-the-pores-averages-and-the-reference-files.md), the pore's averages and the reference files (FR-61,
  VER-154 to VER-157; [RUL-12.02-1 to
  RUL-12.02-7](../../../specification/history/wp12.02-the-pores-averages-and-the-reference-files.md)), as #1251, tagged
  `v0.10.0-alpha.12` unless another stream's package merges first.
- **Next:** `/np-plan wp 12.03`.
- **From another stream:** nothing is waited for. WP15.05 also records answers under `web/tests/answers/`; the later merge
  records them again. Phase 15's trust summary shows a run's class once WP12.06 has merged.
- **Waiting on the author:** for WP12.04, one session on the computer that holds the trajectory; before WP12.05, the two
  salts of a PlyAB measurement.
