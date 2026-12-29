---
type: Ruling Record
title: "8.2 7.13: The mesh-error estimate, agreed 4 December 2026"
description: "Records the author's rulings at WP7.13's plan: a user asks for a result's mesh error with one command that solves four meshes, or as a sweep's output; and the estimate's order is proved on a current known exactly, a problem that this package builds, in place of the thin-film benchmark, which shows no convergence."
---

#### 8.2 7.13: The mesh-error estimate, agreed 4 December 2026

Rulings by the author on 4 December 2026, at `/np-plan wp 7.13` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9), committed as `eca933a` on the code at `f1ed6b6`, which put two
questions in one call, each with its options and their consequences. The author took the first recommendation and
answered the second in words. A second helper on Fable 5.2 at high effort, chosen by the author (RUL-p683-1),
recorded the rulings, found the problem the second asks for and finished the plan. The plan's other decisions were
decided by the plan: they are in [the plan](../../records/plans/phase-7/wp7.13-the-mesh-error-estimate.md), not here.

Not asked again, as already ruled: that Phase 7 adds the estimate, on request, the reported value staying the case
mesh's, with four meshes or a safety factor, the ratio from the element counts and differences above Newton's
floor, and that its ladder meets REV-286's trial (§8.2.53 BC9); that a mark a package's plan registers is set
before its test runs (RUL-P7.1-8); and that the build runs in lanes where they pay (RUL-p722-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.13-1 | *Added 4 December 2026, at WP7.13's plan.* **A user asks with one command, which solves four meshes; a sweep over the mesh's size reports the same.** Asked "How should a user ask?", with FR-46 saying "on request" and neither how the request is made nor how many meshes it solves, and offered one command with four meshes (*the recommendation*), three meshes by default with the bar tripled unless the user asks four, and the sweep's output alone with no command, the author chose "One command, four meshes (Recommended)" | `mesh_error` is a sweep's own output, as `reversal_crossing` is: on each line of three or more members that differ only in `numerics.mesh.size_scale`, the estimate of each quantity, into the dataset. `nanopnp mesh-error <case>` and `Session.mesh_error(case, meshes=4, ratio=1.5)` plan that sweep from the case's own mesh, run it and print the table. The command has no flag for the ladder, as IF-02's NOTE on configuration requires: another ladder is the method's arguments or a written sweep. Four meshes cost 7.5 to 12 times the case's run | NUM-32's NOTE on the estimate, new; §5.3.1's NOTE on `outputs`; §5.3.4; IF-02's NOTEs on reading and on configuration, in this commit. Open: WP7.13 |
| RUL-7.13-2 | *Added 4 December 2026, at WP7.13's plan.* **The order of a current is proved on a problem whose current is known exactly, found in this package.** Asked "What should the proof require there?", on VER-16, the limiting current of a thin film, where the prototype found nothing to show: between the test's mesh and finer ones the current changes by less than the solver's stopping tolerance lets the estimate read, and its 1.7 % from the textbook value is the formula's approximation, not the mesh's. Offered: show on VER-16 that the estimate reads no order and says so (*the recommendation*); leave VER-16 out; or find a benchmark with an exact current first, by stopping and amending the phase. The author answered: "3, but do it on this WP." | The package finds, or builds, a problem whose current is known exactly and converges visibly, and proves the order of a current on it, with no amendment of the phase first. The plan found one: a Gouy–Chapman layer on a charged wall between two coaxial electrodes solves classical PNP exactly, and its current, the bulk's conduction with the layer's surface conduction, is in closed form; a prototype converges to it at fourth order, to 1.05 × 10⁻⁶ on 5,988 elements. It is VER-100's mark (c). VER-16 is not among VER-100's benchmarks; the `floor` verdict is proved on VER-18. The phase plan's WP7.13 entry is widened by the new problem | VER-100 and its NOTE, new; Appendix A's FR-46 row; the Phase 7 plan's WP7.13 entry and its verification row, in this commit. Open: WP7.13 |
