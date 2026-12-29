---
type: Ruling Record
title: "8.2 7.04: The fields, agreed 2 December 2026"
description: "Records the author's ruling at WP7.04's plan: the fields of a run solved with third-order elements are kept at the ten points per cell that hold them exactly and read by their own basis, so a map, a cut, a probe and a difference work at every element order a case accepts, and none is refused."
---

#### 8.2 7.04: The fields, agreed 2 December 2026

Ruling by the author on 2 December 2026, at `/np-plan wp 7.04` under `/np-carry`, on branch `ccr-2d062213-j1shhf`.
The author chose Fable 5.2 at high effort for the plan's draft (§8.2.56 BF9) and for the helper that finished it
(RUL-p683-1). The draft, committed as `d687d0b` on the code at `fc98102`, put one question with its three options,
their consequences and a preview; it was answered by choosing an option. The plan's seven other decisions were
decided by the plan or settled by §8.2.50 AZ2 and AZ5: they are in
[the plan](../../records/plans/phase-7/wp7.04-the-fields.md), not here.

Not asked again, as already ruled: that a map, a cut and a probe read the solved field by its cell's own basis,
of `ln c` on the logarithmic branch, and that the values read between nodes change with it (§8.2.50 AZ2; REV-270);
that the library writes the solved-fields file under a new schema name and converts no earlier file (§8.2.50
AZ5); and that the quadratic's read is gated at 10⁻¹² (the Phase 7 plan's criterion 3; RUL-P7.1-8).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.04-1 | *Added 2 December 2026, at WP7.04's plan.* **The fields of a run solved with third-order elements are kept at ten points per cell and read exactly.** A case may set each of `numerics.elements` to `P1`, `P2` or `P3`. A run's fields are kept at the six points per cell that hold a second-order field, so a third-order field is right at those points and, unmarked, a second-order stand-in between them; AZ2 left a run above order 2 "refused or read through the backend", for the fields package's plan to decide (the Phase 7 plan's open decision 13). Asked "What should the program do when the fields of a run solved with third-order elements are asked for?" and offered "Refuse, and say why" (*the recommendation*), "Read it exactly, at ten points per cell" and "Read it through the solver library", the author chose "Read it exactly, at ten points per cell" (*against the recommendation*) | No view refuses an element order a case accepts. Each domain's fields, Ω's and Ω_w's apart, are kept on the nodes of the highest order among them, the six of a second-order cell at least: at order 3 the corners, the two thirds of each edge and the centroid, where every field of the domain is sampled, and a point is read by the ten cubic basis functions, of `ln c` on the logarithmic branch. A lower-order field on those nodes is read exactly too. A run at order 2 keeps its nodes and its nodal values. A third-order run's fields hold about 2.2 times the nodes, and its fields file is as much larger. The XDMF export keeps the six-node cells, XDMF naming no ten-node triangle: a third-order field there is exact at its nodes alone, which IF-07's NOTE states and REV-7.04-1 carries to WP7.11. Measured before the plan was written: a cubic read back within 4 × 10⁻¹⁴ of its largest magnitude on both branches, where the six points miss by 1.6 × 10⁻³ | §3.1's NOTE on a field read between its nodes; IF-07's NOTE on field export; §5.3.3's NOTE on the solved-fields file; VER-91 (f), in this commit. §8.2.50 AZ2's sentence on a run above order 2 is amended by this row. Open: WP7.04 |
