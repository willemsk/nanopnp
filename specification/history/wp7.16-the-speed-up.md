---
type: Ruling Record
title: "8.2 7.16: The speed-up, agreed 5 December 2026"
description: "Records the author's rulings at WP7.16's plan: each part of a solve at most half, twice or a twentieth of its reference, QR-07's seconds and gigabytes from the whole solve timed on the development machine with a margin, and the equations built on every core unless a count is set."
---

#### 8.2 7.16: The speed-up, agreed 5 December 2026

Rulings by the author on 5 December 2026, at `/np-plan wp 7.16` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9), committed as `d28cdc3` on the code at `e715582`, which put three
questions in one call, each with its options, their consequences and a preview. The author took the recommendation
of all three. A second helper on Opus 5.5 at high effort, chosen by the author (RUL-p683-1), recorded the rulings and
finished the plan. The plan's other decisions were decided by the plan: they are in
[the plan](../../docs/plans/phase-7/wp7.16-the-speed-up.md), not here. The draft's probe of Intel's PARDISO,
`uv run --with mkl`, was refused by the session's permissions and the author has not allowed it; that is not a
ruling, and the plan records PARDISO's timing as not run.

Not asked again, as already ruled: that each threshold is registered in the plan before anything is timed and no
target is fixed, a cost over its threshold fixed or carried (§8.2.12 M2; §8.2.50 AZ6); that QR-07's "acceptable"
becomes seconds and gigabytes for the whole solve on a named machine, set by this package (§8.2.53 BC12); that the
assembly is cut before the linear solver and the backend is not swapped (§8.2.24 Z6); that a missed new criterion
is fixed or put to the author before the merge (RUL-P7.1-8); and that the build runs in lanes where they pay
(RUL-p722-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.16-1 | *Added 5 December 2026, at WP7.16's plan.* **Each part of a solve has a limit of half, twice or a twentieth.** Asked "How large may each part of a solve be before this package must fix it or leave it as an open item?", with nothing written down, a 16,000-cell tube last timed at 13 minutes, 72 % of it building the equations, and each corrected step 3 to 4 times a classical one, and offered half, twice and a twentieth (*the recommendation*), a third, one and a half times and a fiftieth, and two thirds, three times and a tenth, the author chose "Half, twice, a twentieth (Recommended)" | On REV-156's tube as a plain run gives it: the Jacobian's assembly and the residual at most 50 % of the solve stage; a Newton step of each rung of NUM-18's stages 7 to 9 at most twice a step of its stage-6 rung; the saving of a held factorisation and each of REV-171's seven costs at most 5 % of its solve stage, walk or plan, a cost under 1 s never over. A cost over its limit after the package's fixes is carried as a review item | None: the limits are registered in [the plan](../../docs/plans/phase-7/wp7.16-the-speed-up.md)'s D2 (AZ6). Open: WP7.16 |
| RUL-7.16-2 | *Added 5 December 2026, at WP7.16's plan.* **QR-07 promises the timed whole solve on the development machine, with a margin.** Asked "What should the requirement on a large solve promise?", with QR-07 saying "acceptable" time and memory on a laptop, which cannot fail, and BC12 asking for seconds and gigabytes on a named machine, and offered the timed solve on the development machine with a margin (*the recommendation*), a timing on the author's laptop too, and a limit the author names now, the author chose "The timed solve on the development machine, with a margin (Recommended)" | The whole solve of session 03's case at 108,512 cells, about 10⁶ unknowns, every correction on, is timed after the package's fixes on the development container; QR-07 promises its seconds times 1.25 and its peak memory times 1.10, each rounded up to two figures, on that machine named by its processor, cores and memory. It is measured again at each phase's close, recorded and not gated | QR-07's row and NOTE, in this commit; its numbers and matrix row, open: WP7.16 |
| RUL-7.16-3 | *Added 5 December 2026, at WP7.16's plan.* **The equations are built on every core unless a count is set.** Asked "When the equations can be built on several processor cores, should a plain run use every core without being asked?", with the equations built on one core today while the linear solver takes every core unless a count is set, a small trial identical on 1, 2 and 4 cores, and the change kept only if at least one and a half times faster on four cores, and offered every core unless a count is set (*the recommendation*) and only when asked, the author chose "Every core unless a count is set (Recommended)" | A solve assembles on the count `--threads`, a sweep's worker or the workbench's threads per solve pinned, and on every core where none was pinned, as the linear algebra does. Where the threaded assembly misses its mark it is reverted and the ruling is spent | QR-07's NOTE on threads, with the change's adoption. Open: WP7.16 |
