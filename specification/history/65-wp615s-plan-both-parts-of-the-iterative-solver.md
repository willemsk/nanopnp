---
type: Ruling Record
title: "8.2.65 WP6.15's plan: both parts of the iterative solver, agreed 29 November 2026"
description: "Records the author's ruling at WP6.15's plan: the package builds both blocks of NUM-22's iterative fallback, the potential with the ions and the flow, the flow's block checked in 2D."
---

#### 8.2.65 WP6.15's plan: both parts of the iterative solver, agreed 29 November 2026

Ruling by the author on 29 November 2026, at `/np-plan wp 6.15` under `/np-carry`, on branch `ccr-a8f5529a-gq95fv`.
NUM-22's fallback has two blocks, `(φ, c_i)` and `(u, p)`, and the Phase 6 plan's entry for WP6.15 lists both. The
plan's first helper found that the 3D pore's benchmark and BN1's measure read the first block alone, that no 3D
benchmark solves the flow (CON-01's NOTE), and that whether the flow is built in 3D is the author's ruling after
WP6.16's trial; leaving a block out narrows the package against its entry, so the choice was the author's. The helper
handed the question back, and the main session put it through `AskUserQuestion`: "How much of the iterative solver
does this package build?" Offered "Potential and ions now" (*the recommendation*: the flow's block would come with the
flow in 3D) and "Both parts now", named in the question as the more general option, which finishes the solver as the
specification words it, the author chose "Both parts now" (*against the recommendation*). The letter series continues
at BO.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| BO1 | **WP6.15 builds both blocks of NUM-22's fallback: the potential with the ions, and the flow.** The phase entry lists both, and the author chose the whole solver over the block the 3D benchmarks read | The package builds the multiplicative split over `(φ, c_i)` and `(u, p)`, the pressure's mean constraint with it. The flow's block is checked against the direct solve in 2D, on five fields, as no 3D benchmark solves the flow; BN1's measure on the pore's 3D mesh reads three fields, as it did. WP6.16's trial prices the flow in 3D with the solver built, and whether the flow is built in 3D stays the author's ruling after it. About 1 agent hour more for the package | NUM-22 and its NOTEs, amended by WP6.15's plan; the Phase 6 plan's WP6.15 entry and open decision 25, in this commit |
