# Phase 6: where the stream stands

**Status: live, the position of the Phase 6 stream; updated 30 November 2026.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 6's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The package that checks the fluid flow in 3D is planned. It adds two checks; a user sees no
change. The first solves the textbook flow in a straight charged tube on a 3D mesh and compares it with the
formula. The second solves a small charged pore in 3D and 2D and compares the current, each ion's share of it and
the flow rate. Planning measured both: the tube lands at a sixth of its allowed 0.1 %, and the pore's 3D answers
close on the 2D ones. You ruled the one open choice: the pore's check runs on a coarse 3D mesh on every push and a
fine one each night.

**Cost.** About 1 session carried, 3 to 5 agent hours and 5 to 7 times you act. Every push's checks grow by about
80 seconds of one of four workers, and each night's by three minutes. Then the close: about 3 sessions, 2 to 3
hours and 4 touches.

**What could go wrong.** Meshes differ slightly between Linux, macOS and Windows: a check that passes here with
under three times its margin could fail there, and would show at night or at the close. Until the repository
setting is on, a pull request behind the main line can still be merged.

**Your call.** Approve the plan by merging its pull request; switch on the setting that requires a branch to be
up to date; delete the kernel's prototype branch. *Recommendation:* all three.

## Position

- **Phase 6 in flight** ([the plan](phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.17 merged**, tagged
  to `v0.7.0-alpha.17`. **The kernel's design is ruled** (§8.2.62; [the design](../../design/kernel.md)).
  REV-6.17-1 to REV-6.17-4 stay deferred to Phase 7; REV-295 is the author's setting (RUL-P6.19-4).
- **WP6.18, the flow in 3D, is planned** ([the plan](wp6.18-the-flow-in-3d.md)): VER-86, VER-14's capillary on a
  3D tube within 10⁻³ in both regimes, and VER-87, the small charged pore's currents and flow rate against its
  axisymmetric twin, both in a new Tier 2 file; no file under `src/` changes. Ruled at its plan: RUL-6.18-1
  ([the record](../../../specification/history/wp6.18-the-flow-in-3d.md)), the coarse mesh on every push and the
  fine one under `slow`. It builds on [WP6.15](wp6.15-the-iterative-solver.md)'s solver and
  [WP6.16](wp6.16-ver-17-on-a-3d-mesh.md)'s trial, and waits on no other stream. The corrections in 3D are not
  built (RUL-P6.19-2). The prototype `prototype/wp6.16-flow-3d` at `a63c036` stays until it merges.
- **Next:** `/np-plan wp 6.18 review`, which under `/np-carry` is the plan's self-check, run at the plan. Then the
  author merges the plan's pull request, `docs: plan WP6.18: the flow in 3D`, and `/np-implement wp 6.18` builds
  it on Opus 5.5 at high effort. **By scope after it:** the close.
