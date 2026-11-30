# Phase 6: where the stream stands

**Status: live, the position of the Phase 6 stream; updated 30 November 2026.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 6's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** You ruled that the fluid flow is solved in 3D, as one more package before the close. It is
checked two ways: against the textbook flow in a straight charged tube, and against the same charged pore solved in
2D, which a trial matched to a third of a percent in the current. The corrections near the wall stay untested in
3D, as you ruled. Two records were corrected, and one sentence now says how a plan names a commit. One repository
setting is yours to switch on.

**Cost.** This amendment: one session and its review. The new package: about 1 session carried, 3 to 5 agent hours
and 5 to 7 times you act. Then the close: about 3 sessions, 2 to 3 hours and 4 touches.

**What could go wrong.** The tube may need a fine 3D mesh to meet its limit; a miss the machine cannot reach comes
to you. Until the setting is on, a pull request behind the main line can still be merged.

**Your call.** Approve the amendment by merging its pull request, now reviewed; switch on the setting that
requires a branch to be up to date; delete the kernel's prototype branch. *Recommendation:* all three.

## Position

- **Phase 6 in flight** ([the plan](phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.17 merged**, tagged
  to `v0.7.0-alpha.17`. **The kernel's design is ruled** (§8.2.62; [the design](../../design/kernel.md)).
  REV-6.17-1 to REV-6.17-4 stay deferred to Phase 7.
- **Amended 30 November 2026** ([the record](../../../specification/history/phase-6.19-the-flow-in-3d-built.md)):
  **WP6.18, the flow in 3D**, before the close, held to VER-14's closed form on a 3D tube and to the charged pore's
  2D twin (RUL-P6.19-1, RUL-P6.19-3); the corrections in 3D are not built (RUL-P6.19-2); REV-294 and REV-299
  fixed, REV-295 the author's setting (RUL-P6.19-4). Open decision 23 is settled; the prototype
  `prototype/wp6.16-flow-3d` at `a63c036` stays until WP6.18 merges.
- **Reviewed 30 November 2026** ([the report](../../code_reviews/pr655.md)): the tube is VER-14's hand-built
  linear solve in both its regimes; the twin's membrane is named; the plan is cut to its cap.
- **Next:** the author's merge of the amendment; then `/np-plan wp 6.18`; then the close.
