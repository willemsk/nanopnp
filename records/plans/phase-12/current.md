# Phase 12: where the stream stands

**Status: WP12.02 is planned and reviewed, 31 December 2026; its plan waits for the author's merge. WP12.01 is merged.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 12's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package prepares the comparison with your paper. The program will compute the averages that
the paper reports inside the pore, such as each ion's mean concentration and the potential's peaks. Your tables, the
measured currents and one small file of the pore's charge go into the repository, so that the check can run on GitHub.
As you ruled, any charge map that a user supplies can be read the way that small file is, and the water now keeps its
mass as it flows.

**Cost.** The package takes about 2 sessions, 13 agent hours and 14 times you act, of the phase's 14, 71 and 93.

**What could go wrong.** The stored check numbers move once more, by about 0.03 % at most in the water flow, and you
approve them. The small charge file may miss its limits against your 50 frames, and the work then stops and comes to you.
Until the package merges, three stored checks go on failing on macOS and Windows after each merge; no pull request is
stopped by that.

**Your call.** Will you merge the plan? Please put a compressed copy of each of the six potential tables, below 10 MB a
file, into your Google Drive folder, and ask whoever else has a say in the measured currents. During the work: your word
on those currents before they become public, and your approval of the moved numbers.

## Position

- **Phase 12** ([the plan](phase-12-validation-of-the-published-model.md); [RUL-P12.1-1 to
  RUL-P12.1-12](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), `v0.10`.
- **Merged:** [WP12.01](wp12.01-the-water-at-rest.md), the water at rest (VER-138; [RUL-12.01-1 to
  RUL-12.01-11](../../../specification/history/wp12.01-the-water-at-rest.md)), as #1226.
- **Planned:** [WP12.02](wp12.02-the-pores-averages-and-the-reference-files.md) (FR-61, VER-154 to VER-157; [RUL-12.02-1 to
  RUL-12.02-4](../../../specification/history/wp12.02-the-pores-averages-and-the-reference-files.md)).
- **Next:** once the author has merged the plan, `/np-implement wp 12.02`.
- **From another stream:** nothing is waited for. WP15.05 also records answers under `web/tests/answers/`; the later merge
  records them again. Phase 15's trust summary shows a run's class once WP12.06 has merged.
- **Waiting on the author:** for WP12.02, the six compressed tables and the word on the measured currents, with a session
  on their computer only if the check's solves do not fit the cloud machine; for WP12.04, one session on the computer
  that holds the trajectory; before WP12.05, the two salts of a PlyAB measurement.
