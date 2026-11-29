---
type: Ruling Record
title: "8.2.64 WP6.14's measure ruled: the iterative solver first, agreed 29 November 2026"
description: "Records the author's ruling on WP6.14's miss: the direct solve on the pore's 3D mesh missed both marks, so NUM-22's iterative fallback is built first, as WP6.15, and measured on the planned mesh against the same marks; VER-17 in 3D and the installed packages become WP6.16 and WP6.17."
---

#### 8.2.64 WP6.14's measure ruled: the iterative solver first, agreed 29 November 2026

Ruling by the author on 29 November 2026, at `/np-implement wp 6.14` under `/np-carry`, on branch
`ccr-6ee47662-49sawl`. WP6.14's plan registered two marks before any run (its D5): one Newton step of VER-17's three
fields on the pore's 3D mesh at a peak of at most 4 GiB and in at most 10 s. On the planned mesh, `maxh` `R/12` with
212,466 unknowns, the step took 6.00 GiB and 51.5 s, UMFPACK's factor 89 % of it; of the three coarser meshes its D6
measured, `R/6` alone met both, at 9.98 s. The building helper handed the question back with the table, and the main
session put it through `AskUserQuestion`. Offered `R/6` on every push (*the recommendation*: the first rung that met
both marks), `slow` at `R/10`, another solver (NUM-22), and the benchmark stopping at its mesh, the author chose
"Another solver first" (*against the recommendation*), in the author's words: "First build the iterative solver the
specification already requires before any 3D capability (NUM-22). Then measure the planned mesh again." The session
numbered the new package by insertion, as §8.2.10 J1 did. The letter series continues at BN.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| BN1 | **NUM-22's iterative fallback is built before VER-17 is solved in 3D, then measured on the planned mesh.** NUM-22 requires the fallback before any 3D capability, and WP6.14's direct solve missed both of its marks on the planned mesh | A package for the fallback is inserted after WP6.14 as WP6.15: VER-17 in 3D and the flow's price become WP6.16, and the installed packages WP6.17, each tag following its number; the close does not move. WP6.15 builds NUM-22's fallback and measures one Newton step of VER-17's fields on WP6.14's planned mesh, 212,466 unknowns, against WP6.14's marks, which stand; a miss goes to the author again. No coarser mesh is adopted. Its plan settles the route within CON-07: PETSc's `PCFIELDSPLIT`, on NUM-21's source-build path and not the pip wheel's, or the same block structure from NGSolve's own Krylov methods and algebraic multigrid, NUM-22 amended in that commit if the second. WP6.14's measure of the direct solve is NUM-22's datum. About 3 sessions, 3 to 6 agent hours and 5 touches more for the phase | NUM-21's NOTE on the direct solve in 3D; NUM-22's NOTE; §8.1's Phase 6 row; §8.3; the Phase 6 plan; Appendix A's CON-01 and FR-40 rows, §5.5's NOTE and ADR-005 renumbered, in this commit. BL4's and BL9's package numbers are amended by this row. Open: WP6.15 |
