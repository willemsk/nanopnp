# Phase 6: where the stream stands

**Status: live, the position of the Phase 6 stream; updated 30 November 2026.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 6's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The phase's last package is built: somebody else's Python package can now add a physics model,
a term of the equations, a solver or a mesher without editing the program. The command line, the workbench and a
script find the same additions, and a run that uses one names the package, its version and a fingerprint of its
code in its record. A package declares the version of the interface it was written for; another is refused by
name, and a broken package stops every command until removed. Every term states the test that proves it; the
three of the program's own with none are marked unverified, beside the equations and in each run's record. The
test that proves it all adds a term from a package written on the fly and gets the expected current to within
0.2 %.

**Cost.** This package so far: 1 session carried, about 3 agent hours and 5 times you acted. Then the review,
then the close.

**What could go wrong.** A package that changes what a door means without raising the version gives no error;
review holds that rule, not a test. The mark on a standard run may read as a fault; it stops nothing.

**Your call.** None now: the review comes next. Whether the flow in 3D is built is still open.

## Position

- **Phase 6 in flight** ([the plan](phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.16 merged**, tagged
  to `v0.7.0-alpha.16`. **The kernel's design is ruled** (§8.2.62; [the design](../../design/kernel.md)).
- **WP6.17, the installed packages, is built** ([the plan](wp6.17-the-installed-packages.md)), its items 1 to 7
  ticked and its pull request `feat: WP6.17 — the installed packages` open: `nanopnp.Registrar` and its eight
  doors, the group `nanopnp.extensions` read once a process, each refusal by package and version, each
  registration in the manifest and the keys, each term's case, and VER-85 at 0.155 %. REV-67 is fixed;
  REV-6.17-1 to REV-6.17-4 stay deferred to Phase 7. Its merge takes `v0.7.0-alpha.17`.
- **Open decision 23**, the flow in 3D on WP6.16's price ([its plan](wp6.16-ver-17-on-a-3d-mesh.md)), is the
  author's; its prototype `prototype/wp6.16-flow-3d` stays at `a63c036` until then.
- **Next:** `/np-ship wp 6.17` on Sonnet 5.5 at medium effort, which under `/np-carry` is its ship step. **By
  scope after it:** the close.
