---
type: Ruling Record
title: "8.2 8.07: Continuum, agreed 9 December 2026"
description: "Records the author's rulings at WP8.07's plan: Region's grips are dragged or stepped by the arrow keys, each value saved as a typed one, and each release, and each pause in a run of arrow steps, starts Build region itself; and each mesh part's size box stands in its row of Mesh's form."
---

#### 8.2 8.07: Continuum, agreed 9 December 2026

Rulings by the author on 9 December 2026, at `/np-plan wp 8.07`, carried by `/np-carry`. The author chose Fable
5.2 at high effort for the plan (§8.2.56 BF9) and lanes where they pay (RUL-p722-1), which the plan's estimate
does not split. The plan's decisions were drafted and grounded on the code at `f4f5807` by the plan's first
helper, which handed back two questions; the main session put them to the author in one call, each with its
options, their consequences and a preview. The author took the recommendation on the second and another option on
the first. A second helper, on Opus 5.5 at high effort, recorded them. The plan's other decisions were decided by
the plan: they are in [the plan](../../docs/plans/phase-8/wp8.07-continuum.md), not here.

Not asked again, as already ruled: that a suite's tools are rows under its items in the tree (WB-75); that
Exposed values lists its values as one box and its view is a table (WB-77); that a form's field stands beside its
label (WB-79); that a dragged cut is saved on release, its plots following while it moves (WB-74); that the
constraint solver waits for the first suite whose outline keeps rules (REV-8.05-2, the author, 8 December 2026);
and that today's workbench keeps its Continuum until WP8.13 (RUL-P8.3-4).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.07-1 | *Added 9 December 2026, at WP8.07's plan.* **Region's grips are dragged or stepped, and each move rebuilds the region.** Asked "How should Region's grips behave in the rebuilt workbench?", since QR-16's NOTE asks a keyboard path for Continuum's handles and REV-245 asks each value at what it measures, while no clause says whether a moved grip builds, and offered a grip dragged and saved on release with the outline drawn until built (*the recommendation*: no build starts unasked), the same with the region rebuilt on release, and no grips, each value typed at its place, the author chose "Drag, and rebuild on release", with its description as written: "As the first, but each release, and each pause in a run of arrow steps, starts Build region itself, so the domains follow the grip after about two seconds." | In the rebuilt workbench Region draws a grip on each face of the membrane, on the reservoir's edge and on an idealised pore's wall. A grip follows the pointer along its axis, steps by the arrow keys once chosen, or moves to a click, and its value is saved as a typed one, a multiple of 0.01 nm. Each release, each click and each pause of 0.5 s in a run of arrow steps starts *Build region* itself, through the queue; a move cancels the model's build in progress, whose values are no longer the file's, and the next pause starts it again. Until the build ends Region draws the outline from the values. A value typed in the form starts no build. The centre and the ion-exclusion offset stay typed | WB-87; the design document's Region row and live link 2; ADR-004's *Plugins*; VER-105 (d), in this commit. Open: WP8.07's items 3, 5 and 6 |
| RUL-8.07-2 | *Added 9 December 2026, at WP8.07's plan.* **Each mesh part's size box stands in its row.** Asked "Where does a mesh part's size box stand in Mesh's form?", since today's Mesh opens a part's one field only while the part is picked (WB-41) and WB-79 lays a table's row of fields out as a small form, and offered a size box in every row (*the recommendation*: every size in sight, and a link to a size finds its box) and one box for the picked part, the author chose "A size box in every row (Recommended)", with its preview as written | Mesh's *Mesh parts* lists the domains, the boundaries and the global size in three tables, a row a part: its name a toggle that draws the part on the map, its size box, typed as a base the scale multiplies, the size used and its source. A part the model's mesh does not use has no box. A link to a part's size selects Mesh's row and focuses its box, no part picked | WB-88; the design document's Mesh row, in this commit. Open: WP8.07's item 6 |
