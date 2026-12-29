---
type: Ruling Record
title: "8.2 7.06: The shell's numbers into the library, agreed 3 December 2026"
description: "Records the author's rulings at WP7.06's plan: the data of the workbench's two 3D scenes move into the library with the numbers of the architecture survey's list, and a mesh-quality bar has one rule for its count and its fill."
---

#### 8.2 7.06: The shell's numbers into the library, agreed 3 December 2026

Rulings by the author on 3 December 2026, at `/np-plan wp 7.06` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9), committed as `59e46e8` on the code at `078128e`, which put two
questions in one round, each with its options, their consequences and a preview. The author answered the first
beyond the recommendation and the second with it, and chose Fable 5.2 at high effort for the helper that finished
the plan (RUL-p683-1). The plan's other decisions were decided by the plan or settled by §8.1: they are in
[the plan](../../records/plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md), not here.

Not asked again, as already settled: that the workbench reads from the library the numbers it computed, and that
a screen of Phase 7 changes only where §8.1's GUI increment for the phase says so (§8.1; QR-13), which keeps the
charge map's and the field maps' two colour-scale rules as they are; and that the workbench's screens are
restructured in Phase 8 (§8.1's Phase 8 row).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.06-1 | *Added 3 December 2026, at WP7.06's plan.* **The data of the workbench's 3D scenes move into the library with the numbers of the survey's list.** The Phase 7 plan's entry names six kinds of number, its criterion 5 reads "the survey's list", which adds the warning that a pore sits off its membrane, and neither names the two 3D scenes, which the render child builds with the solver library's own drawing call. Asked "Which of the numbers that the workbench works out in its own code should this package move into the library?" and offered "The survey's list" (*the recommendation*: the phase's own completion check reads that list, which leaves the drawing of the 3D scenes in the workbench), "The entry's six only" and "The list and the 3D scenes", the author chose "The list and the 3D scenes" | WP7.06 moves the four rows the architecture survey tags QR-13, the membrane-offset warning among them, and the data of the two scenes: the library builds a solved field's scene and the deployed coefficient's from a restored solution and from the coefficient the solve assembles, and hands back the scene's data, the name drawn, the element count and the sampled extremes. The render child keeps the process, the run's state and artefacts, the fixed colour range, the scene files and their sweep, and imports no backend; the workbench stays in VER-65's recorded set through its self-test. The package gains a decision, a work item and a Tier 1 test of a scene against the solved field at its nodes | §5.1's row of `post/`, in the finished plan's commit, with the Phase 7 plan's WP7.06 entry and its criterion 5; QR-13's recorded set does not grow. Open: WP7.06 |
| RUL-7.06-2 | *Added 3 December 2026, at WP7.06's plan.* **A mesh-quality bar has one rule for its count and its fill.** The workbench counts the elements of each of the ten bars with one rule and fills a clicked bar's elements with another: measured, the two disagree for an element whose quality is exactly 0.3, 0.6 or 0.7, which is counted one bar below the bar that fills it; a stored mesh holds no 0.3, which the quality gate refuses. §8.1's GUI increment for Phase 7 lists the screens that change, and no count is among them. Asked "Should the library hold one rule for a mesh-quality bar's count and its fill?" and offered "One rule" (*the recommendation*: a bar's count then always equals what a click fills, and a count can move only for an element exactly on an edge) and "Leave both as they are", the author chose "One rule (Recommended)" | The library holds the rule: ten bars with edges at the tenths, each closed below and open above, the last closed above, and a bar's count is the number of elements its fill selects. On the Mesh tool's histogram an element whose quality lies exactly on the edge between two bars is counted with the upper one, where it was counted with the lower: a count can differ from the one shown before for such an element alone | §8.1's GUI increment for Phase 7, in the finished plan's commit. Open: WP7.06 |
