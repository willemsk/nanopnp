# Phase 6: where the stream stands

**Status: live, the position of the Phase 6 stream; updated 29 November 2026.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 6's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The second 3D check is merged. An uncharged pore's conductance, solved on a 3D mesh with the
iterative solver, lands within a fifth of a percent of the textbook formula on both meshes. A short trial then
solved the fluid flow in 3D with no change to the program: on the larger pore a whole solve takes two minutes and
1.6 GB. Before the phase goes on, the way the work is run changes so that up to three phases can be built side by
side. A user notices nothing.

**Cost.** The rest of the phase: about 6 sessions, 4 to 6 agent hours and 8 touches.

**What could go wrong.** A fault that shows only on the planned mesh is caught the night after its merge.

**Your call.** Whether the flow in 3D is built, on its price; then the plan of the installed packages.

## Position

- **Phase 6 in flight** ([the plan](phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.16 merged**, tagged
  to `v0.7.0-alpha.16`. **The kernel's design is ruled** (§8.2.62; [the design](../../design/kernel.md)).
- **WP6.16, VER-17 in 3D and the flow's price, is delivered** ([the plan](wp6.16-ver-17-on-a-3d-mesh.md);
  [PR #640](https://github.com/willemsk/nanopnp/pull/640)): VER-84 at 0.194 % on `R/6` every push and `R/12` under
  `slow` (§8.2.66 BP1); the flow's price is open decision 23's, its prototype `prototype/wp6.16-flow-3d` at
  `a63c036`. It builds on WP6.14's mesh ([its plan](wp6.14-the-pores-3d-mesh.md)) and WP6.15's solver
  ([its plan](wp6.15-the-iterative-solver.md)), and fixed REV-304 to REV-306. **By scope:** WP6.17, the installed
  packages; the close.
- **Next:** the concurrent-development chore
  ([its plan](../sessions/concurrent-development.md)) merges first. Then decide the flow in 3D (open decision 23)
  and plan WP6.17.
