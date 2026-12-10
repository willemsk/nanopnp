---
type: Ruling Record
title: "8.2 8.08: Molecular, agreed 10 December 2026"
description: "Records the author's rulings at WP8.08's plan: Molecular's titratable groups stand in a table beside the molecule, picked both ways, with no window over the view; and a build of the structure that one of its seven checks stopped is said in the workbench's own words. Whether the View tool also sets the charge colours waits for a choice panel the author asked to see first."
---

#### 8.2 8.08: Molecular, agreed 10 December 2026

Rulings by the author on 10 December 2026, at `/np-plan wp 8.08`, carried by `/np-carry`. The author chose Fable
5.2 at high effort for the plan (§8.2.56 BF9) and serial work (RUL-p722-1). The plan's decisions were drafted and
grounded on the code at `4630be2` by the plan's first helper, which handed back three questions; the main session
put them to the author in one call, each with its options and their consequences. The author took the
recommendation on the first, another option on the third, and on the second asked to compare its options by eye
before ruling: a choice panel of the two is published as round 1 of the digest `molecular`, and that ruling joins
this record as a row when it is marked. A second helper, on Opus 5.5 at high effort, recorded them. The plan's
other decisions were decided by the plan: they are in [the plan](../../docs/plans/phase-8/wp8.08-molecular.md),
not here.

Not asked again, as already ruled: that a suite's tools are rows under its items in the tree (WB-75); that a
tool's pane stands left of its view (WB-39); that the settings open as a window over the open tool (WB-39); that a
residue is picked from a list as on the canvas (WB-24); that a build a check of the region or the mesh stopped is
said in the workbench's words (WB-89); and that today's workbench keeps its Molecular until WP8.13 (RUL-P8.3-4).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.08-1 | *Added 10 December 2026, at WP8.08's plan.* **The titratable groups stand in a table beside the molecule.** Asked "Where should Molecular's lists of residues stand in the new workbench?", since today *Titratable groups*, *States left unapplied* and the warnings each open a window over the view (REV-241), and offered a table view beside the molecule with a filter, picked both ways (*the recommendation*), the windows as today, and folded tables in the form, the author chose "A table beside the molecule (Recommended)" | Protonation, Charge edit and View open *Titratable groups* as a table view in a second area beside the molecule: a row per group of the first frame, a filter box whose words keep the rows that hold each, a row picked by a click or by Enter selecting its residue in the molecule, a residue picked in the molecule marking its rows and scrolling the first into view. *States left unapplied* and the warnings are folded tables of the form. No window opens over the view. The interface gains a view opened beside, a table's row keys, picks and filter, and the molecule's picks | WB-90, in this commit; VER-102 (m), VER-103 (l), (m) and VER-106 (e), (f) at the plan's finish. Open: WP8.08's items 1 to 3 and 5 |
| RUL-8.08-2 | *Added 10 December 2026, at WP8.08's plan.* **Each of the structure's seven checks is said in the workbench's words.** Asked "When a check stops a build of the structure, which checks should the workbench say in its own plain words?", since WB-89 words the checks of the region and the mesh alone and the deposited 2WCD file stops every first build at the orientation check, and offered the orientation check alone (*the recommendation*), all seven checks of the structure now, and none until WP8.16, the author chose "All seven checks of the structure now" | A build of the ensemble that the azimuthal spacing, rotation angle, orientation, axis displacement, channel, channel coverage or channel convergence check stopped has the note WB-89 sets: a plain title, what is wrong with the measured numbers as the workbench shows numbers, what to change, and a link to that value; a check no value causes says so and asks for a report. The structure's gate errors carry their check and their numbers as the region's do; the library's messages are unchanged. A raise of the structure's stage that is no named check, as the channel's drift, keeps the library's message under "The build of the ensemble stopped" | WB-91, in this commit; VER-48's gate tests and VER-106 (b) at the plan's finish. Open: WP8.08's item 4 |
