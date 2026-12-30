# Phase 12: where the stream stands

**Status: WP12.01 delivered and merged, 30 December 2026. Next is WP12.02, not yet planned.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 12's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package prepares the comparison with your paper. The program will compute the averages that
the paper reports inside the pore, such as each ion's mean concentration and the potential's peak. Your tables, the
measured currents and one small file of the pore's charge go into the repository, so that the check can run on GitHub.

**Cost.** The phase as a whole is about 14 sessions, 71 agent hours and 93 times you act. The package's own plan will give
its share.

**What could go wrong.** The program may refuse the small charge file on its mesh, as it refused an earlier one. The
package then brings you the choice before anything is compared. Until its first step is done, the stored check numbers fail
on macOS and Windows after each merge, because only Linux has the new ones; no pull request is stopped by that.

**Your call.** Nothing on the first package, which brought the water to rest. For the next one, a session on the computer
that holds the charge frames, and a ruling on the mass balance that the program states.

## Position

- **Phase 12** ([the plan](phase-12-validation-of-the-published-model.md); [RUL-P12.1-1 to
  RUL-P12.1-12](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), `v0.10`.
- **Merged:** [WP12.01](wp12.01-the-water-at-rest.md), the water at rest (VER-138; [RUL-12.01-1 to
  RUL-12.01-11](../../../specification/history/wp12.01-the-water-at-rest.md)), as #1226, tagged the next `v0.10` alpha
  at its merge.
- **Next:** `/np-plan wp 12.02`, which first folds in the other platforms' pins
  ([REV-12.01-1](../../project/review/REV-12.01-1.md)).
- **From another stream:** nothing is waited for. Phase 15's trust summary shows a run's class once WP12.06 has merged.
- **Waiting on the author:** one session on the computer that holds the charge frames, for WP12.02, and one for WP12.04;
  before WP12.05, the two salts of a PlyAB measurement.
