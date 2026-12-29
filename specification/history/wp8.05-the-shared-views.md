---
type: Ruling Record
title: "8.2 8.05: The shared views, agreed 7 December 2026"
description: "Records the author's rulings at WP8.05's plan: a cut's line dragged across a map is followed by its plot and its table of values while it moves, not only when the drag ends; and the package's digest is about eight cards, a still of each view and four short moving pictures of the behaviours, each card one plain question."
---

#### 8.2 8.05: The shared views, agreed 7 December 2026

Rulings by the author on 7 December 2026, at `/np-plan wp 8.05`, in a session of its own. The author chose Fable
5.2 at high effort for the plan (§8.2.56 BF9) and lanes where they pay (RUL-p722-1), which the plan's estimate
splits in two. The plan's decisions were drafted and grounded on the code at `331dc64`; a brief in the chat named
what was settled and what the plan decides, and two questions went to the author in one call, each with its
options, their consequences and a preview. The author took both recommendations. The plan's other decisions were
decided by the plan: they are in [the plan](../../records/plans/phase-8/wp8.05-the-shared-views.md), not here.

Not asked again, as already ruled: that vtk.js draws every (r, z) view, Plotly every plot of y against x and Mol*
the molecule (RUL-8.02-3); that a click on a map places the cut or a probe to 0.01 nm and typed values move them
(the design document's live link 3); that a view keeps a strip of its own tools and a readout line, and what is
saved with it stands in the form (WB-65); that the 3D view and arrows are plot types of the tree (WB-56); and that
today's workbench is not the reference for the rebuilt one's look (RUL-8.04-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.05-1 | *Added 7 December 2026, at WP8.05's plan.* **A dragged cut's plot follows it while it moves.** Asked "When you drag the cut's line across a map, when should its plot and its table of values redraw? Today the cut is placed by a click and moved by typed values, never dragged; the design document gives the drag to this step and does not say whether the plot follows during the drag or after it.", and offered following while dragging (*the recommendation*: sweeping a cut to explore a field is the reason to drag it) and following when the drag ends, the author chose "Follow while dragging (Recommended)", with its preview as written | In the rebuilt workbench a cut's line follows the pointer, and each plot and table that draws the cut reads the server again as it moves, one read in flight at a time and the newest position waiting, about ten times a second without a graphics card; the position is written when the pointer is released. The arrow keys and a typed value move the cut the same way, each step written. On a large solve the plot may trail the line, which the package's speed marks report. The tree of results, WP8.12, draws its cuts on these views | The design document's live link 3 and WB-74; VER-103 (d). Added 7 December 2026. Open: WP8.05 builds it |
| RUL-8.05-2 | *Added 7 December 2026, at WP8.05's plan.* **The package's digest is a few cards, with moving pictures for the behaviours.** Asked "How do you want to judge the shared views at the end of this step? Their news is behaviour (a cut dragged, a vertex moved, the zoom), which a still picture cannot show, and you found the frame's digest of near-identical whole screens hard to judge (REV-8.04-9). The chore that reworks the digest's procedure is not done yet.", and offered a few cards with moving pictures (*the recommendation*: it shows the behaviour, and cuts the cards from twenty to eight), stills only, and moving pictures with a page to try, the author chose "Few cards, moving pictures (Recommended)", with its preview as written | WP8.05's digest holds about eight cards: a still of the map with every layer on, of the plot along a cut, of the molecule and of the equations, one of them again in the dark theme, and four moving pictures of about four seconds, the cut dragged, an outline's vertex dragged, a pan and zoom, and a view moved between panes. Each card asks one plain question, takes a free note first and then a verdict, and keeps its identifiers folded away. A moving picture is an animated PNG a kept script records from one scripted gesture. No page to try is published. The procedure's chore (REV-8.04-9) stays open and may take this form over | None: the plan's D11. Open: WP8.05's items 9 and 10 |
