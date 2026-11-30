# Phase 6: where the stream stands

**Status: live, the position of the Phase 6 stream; updated 30 November 2026.** Navigation;
`SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 6's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The package that checks the fluid flow in 3D is built; a user sees no change. The first check
solves the textbook flow in a straight charged tube on a 3D mesh: it lands within a sixth of its allowed 0.1 % of
the formula. The second solves a small charged pore in 3D and in 2D and compares the current, each ion's share of
it and the flow rate: on the coarse mesh of every push, within 0.35 % and 0.71 % against 1 % and 2 %; on the fine
mesh of each night, within 0.12 % and 0.14 % against half of those.

**Cost.** This package so far: 1 session carried, about 1.3 agent hours and 3 times you acted. Every push's checks
grow by about 83 seconds of one of four workers, and each night's by three and a half minutes. Then the review,
then the close: about 3 sessions, 2 to 3 hours and 4 touches.

**What could go wrong.** Meshes differ slightly between Linux, macOS and Windows: the checks pass here with about
three times their margin, and a platform that misses would show at night or at the close. Until the repository
setting is on, a pull request behind the main line can still be merged.

**Your call.** None now: the review comes next. After the merge, delete `prototype/wp6.16-flow-3d`, switch on the
setting that requires a branch to be up to date, and delete the kernel's prototype branch.

## Position

- **Phase 6 in flight** ([the plan](phase-6-library-foundations.md)), `v0.7`: **WP6.01 to WP6.17 merged**, tagged
  to `v0.7.0-alpha.17`. **The kernel's design is ruled** (§8.2.62; [the design](../../design/kernel.md)).
  REV-6.17-1 to REV-6.17-4 stay deferred to Phase 7; REV-295 is the author's setting (RUL-P6.19-4).
- **WP6.18, the flow in 3D, is built** ([the plan](wp6.18-the-flow-in-3d.md)), its items 1 to 5 ticked and its
  pull request `feat: WP6.18 — the flow in 3D` open: VER-86, VER-14's capillary on a 3D tube, at 4.1 × 10⁻⁵ and
  1.7 × 10⁻⁴ against 10⁻³, and VER-87, the small charged pore's currents and flow rate against its axisymmetric
  twin, in `tests/tier2/test_three_d_flow.py`; no file under `src/` changes. RUL-6.18-1, RUL-P6.19-1 and
  RUL-P6.19-3 hold by them. Its merge takes `v0.7.0-alpha.18`; after it the author deletes
  `prototype/wp6.16-flow-3d` (BJ3).
- **Next:** `/np-ship wp 6.18` on Sonnet 5.5 at medium effort, which under `/np-carry` is its ship step. **By
  scope after it:** the close.
