---
type: Ruling Record
title: "8.2 6.18: the flow in 3D, agreed 30 November 2026"
description: "Records the author's ruling at WP6.18's plan: the charged pore's flow in 3D is held to its axisymmetric twin on a coarse mesh on every push, and on a fine mesh each night and before a release."
---

#### 8.2 6.18: the flow in 3D, agreed 30 November 2026

A ruling by the author on 30 November 2026, at `/np-plan wp 6.18` under `/np-carry`, on branch
`ccr-a7925bce-g2k26q`. The author chose Fable 5.2 at high effort for the plan (§8.2.56 BF9). The plan put one
question, once, with three options. RUL-P6.19-3 had left the mesh of every push to this plan, within §7.6 and the
600 s bound; the plan sorted it as the author's, since it trades time on every push against the size at which the
benchmark gates, as §8.2.66 BP1's question did for the uncharged pore. The plan's seven other decisions were
decided by the plan, the twin's tolerances among them, which RUL-P6.19-3 has the plan argue before the first run:
they are in [the plan](../../records/plans/phase-6/wp6.18-the-flow-in-3d.md), not here.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-6.18-1 | *Added 30 November 2026, at WP6.18's plan.* **The charged pore's flow in 3D is held to its twin on a coarse mesh on every push, and on a fine mesh each night and before each release.** RUL-P6.19-3 left open which mesh runs on every push (the Phase 6 plan's open decision 27). Planning measured the 3D solve on the pore's mesh asked for at 2.5 nm: with 0.5 nm on the wall, 82,093 unknowns, 48 s and 0.8 GiB, the current 0.33 % and the flow rate 0.71 % from the twin's; with 0.25 nm, 255,246 unknowns, 177 s and 2.6 GiB, 0.11 % and 0.14 %. The session offered the coarse mesh on every push with the fine one each night (*the recommendation*: as §8.2.66 BP1 ruled for the uncharged pore, the push growing by the 80 s the amendment named), the fine mesh on every push, and the coarse mesh alone. The author chose "Coarse every push, fine nightly (Recommended)" | VER-87 is one test over two meshes. With 0.5 nm on the wall it carries no marker and holds the total current and each ion's current within 1 % of the twin's and the flow rate within 2 %. With 0.25 nm it runs under `slow`, which §7.6 runs each night on the three platforms and before a tagged release, and holds half of each, 0.5 % and 1 %. §7.6 allows the `slow` case: the coarse one gates the same claim on the same kind of input on every push. The tolerances are the plan's (its D6), three times the error that the 3D mesh's own refinement estimates, fixed before the benchmark first runs (RUL-P6.19-3). A fault that shows on the fine mesh alone is caught the night after its merge, and opens the nightly issue. Every push grows by about 80 s of one of the gate's four workers, and each night by about three minutes | VER-87's row and NOTE, new, in this commit; the Phase 6 plan's open decision 27. The test with WP6.18. Open: WP6.18 |
