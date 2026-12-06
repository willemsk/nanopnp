---
type: Ruling Record
title: "8.2 8.02: The alternative, measured, agreed 6 December 2026"
description: "Records the author's rulings at WP8.02's plan: the trial's field map is drawn and measured both by vtk.js and by a canvas of the project's own, beside the chart library's three routes, and the author judges the new map from the report's numbers, pictures of it on each route and a private page to try."
---

#### 8.2 8.02: The alternative, measured, agreed 6 December 2026

Rulings by the author on 6 December 2026, at `/np-plan wp 8.02` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9) and lanes where they pay (RUL-p722-1), which the plan's estimate
left serial. The draft, committed as `c09b0a5` on the code at `1e815ec`, put two questions in one call, each with
its options, their consequences and a preview; the author took both recommendations. A second helper on Opus 5.5
at high effort, chosen by the author (RUL-p683-1), recorded the rulings and finished the plan. The plan's other
decisions were decided by the plan: they are in
[the plan](../../docs/plans/phase-8/wp8.02-the-alternative-measured.md), not here.

Not asked again, as already ruled: that on C2's miss the map is drawn by vtk.js or a canvas of the project's own,
measured by WP8.01's scripts, and the author then rules WB-57 (RUL-P8.2-12); that K4's miss on the `mesh3d` route is
settled with it (REV-8.01-2); that the map's smoothness gates in software, and on a Colab T4 where that route works
(RUL-P8.1-5); that the marks' numbers and protocols are WP8.01's (RUL-P8.2-13); and that the trial changes nothing a
user runs (RUL-P8.1-2).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.02-1 | *Added 6 December 2026, at WP8.02's plan.* **Both other ways of drawing the map are built and measured, side by side.** Asked "WP8.02 redraws the field map another way, because its zoom missed the smoothness mark in the chart library (Plotly). Your ruling on a miss names two other ways, vtk.js or a canvas of the project's own, and leaves open whether one or both are tried. Which should be built and measured before you choose the map's renderer? Measuring both is the more general: it keeps both choices open until the numbers are in.", and offered both side by side (*the recommendation*: only both numbers weigh a solid upstream library against the phase's bar on a design that needs a graphics card), vtk.js alone and the canvas alone, the author chose "Both, side by side (Recommended)", with its preview as written | The trial's `fields` plugin draws the map by two more routes, `vtk` (vtk.js 38.2.2 through WebGL) and `canvas` (a 2D canvas of the project's own, its bitmap rastered in a worker), beside Plotly's `heatmap`, `contour` and `mesh3d`, which are measured again on the same tree as the control. C1 and C2 run on all five routes in the container and on the T4; every other mark of the kit runs once for each new route; the criteria that name the map are walked again on each. The report puts both before the author, who then rules the renderer of (r, z) maps, K4's route and Plotly's reach | None now: WB-57 and RUL-P8.2-12 stand until the author's ruling at WP8.02's ship, which amends WB-57 where it stands. Open: WP8.02 |
| RUL-8.02-2 | *Added 6 December 2026, at WP8.02's plan.* **The author judges the new map from numbers, pictures and a page to try.** Asked "How do you want to judge the new map before you rule on its renderer? The mark that missed is smoothness, which a picture cannot show. WP8.01 gave you pictures and a private page to try; nothing says whether WP8.02 does.", and offered numbers, pictures and a page to try (*the recommendation*: smoothness is felt, not seen, and WP8.01's page set the precedent, RUL-8.01-2) and numbers and pictures alone, the author chose "Numbers, pictures and a page to try (Recommended)", with its preview as written | The report holds every mark's number by route and machine; renders of the map and its cut on `heatmap`, `canvas` and `vtk`, in both themes, sit beside it; and the trial's static build is published as a private page, its frozen answers named within the artifact host's limits (no `%` in a path, listed extensions alone), which fixes REV-8.01-1. A build the page cannot hold leaves the numbers and the pictures, and the report says so | None: the Phase 8 plan's WP8.02 entry stands, the page added beside its report. Open: WP8.02 |
