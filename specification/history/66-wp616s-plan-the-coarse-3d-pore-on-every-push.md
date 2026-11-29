---
type: Ruling Record
title: "8.2.66 WP6.16's plan: the coarse 3D pore on every push, the planned mesh nightly, agreed 29 November 2026"
description: "Records the author's ruling at WP6.16's plan: VER-17's pore in 3D runs on every push on the coarse mesh, and on the planned mesh each night and before a release."
---

#### 8.2.66 WP6.16's plan: the coarse 3D pore on every push, the planned mesh nightly, agreed 29 November 2026

Ruling by the author on 29 November 2026, at `/np-plan wp 6.16` under `/np-carry`, on branch `ccr-c673cc9f-c36jx2`.
WP6.14's plan registered the pore's 3D benchmark on every push with no marker, on its planned mesh, `R/12` with
212,466 unknowns, once one Newton step there met the marks of 4 GiB and 10 s (the Phase 6 plan's open decision 22);
WP6.15's solver met them. The plan's first helper measured the whole test on one thread: 60.4 s and 1.14 GiB on the
planned mesh, 15.4 s of it NUM-17's gates, which the step's mark did not count, and 19.4 s and 0.49 GiB at `R/6`,
85,317 unknowns, each mesh 0.194 % from the closed form against the 2 % allowed. The choice trades time on every push
against the size the benchmark gates at, so it was the author's. The helper handed the question back, and the main
session put it to the author: "How large should the 3D pore test be that runs on every push?" Offered the planned
mesh on every push (*the recommendation*: only there does the iterative solver run at its measured size before a
merge), the coarse mesh on every push with the planned one each night, and the coarse mesh alone, the author chose
"Coarse every push, planned nightly" (*against the recommendation*). The letter series continues at BP.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| BP1 | **VER-17's pore in 3D runs on every push on the coarse mesh, and on the planned mesh each night and before each release.** The author chose "Coarse every push, planned nightly": the coarse mesh, 85,317 unknowns, runs on every push in about 20 seconds; the planned mesh runs each night on the three platforms and before each release | WP6.16's benchmark is one test over two meshes, each held to VER-17's 2 %: `R/6` with no marker, and `R/12`, the mesh NUM-22's marks were met on, under `slow`, which §7.6 runs each night on the three platforms and before a tagged release. §7.6 allows both: the coarse case gates the same claim on the same kind of input on every push, and it passes with ten times the tolerance's headroom. WP6.14's registration of the planned mesh on every push with no marker is amended by this row. A fault that shows on the planned mesh alone is caught the night after its merge, and opens the nightly issue. No cost added | VER-84's row and NOTE, new, with WP6.16's item 3; the Phase 6 plan's WP6.16 entry, open decision 22 and criterion 14, in this commit. Open: WP6.16 |
