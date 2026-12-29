---
type: Ruling Record
title: "8.2 8.11: The results file, agreed 13 December 2026"
description: "Records the author's ruling at WP8.11's plan: a project's saved comparisons move into the results file when the project's results are first opened, not when the project is opened, so that the package changes nothing a user sees and today's workbench keeps its Comparison screen until it leaves."
---

#### 8.2 8.11: The results file, agreed 13 December 2026

A ruling by the author on 13 December 2026, at `/np-plan wp 8.11`, carried by `/np-carry`. The author chose Fable
5.2 at high effort for the plan (§8.2.56 BF9) and lanes where they pay (RUL-p722-1). The plan's decisions were
drafted and grounded on the code at `4b3976d` by the plan's helper, which handed back one question; the main
session put it to the author with its three options and their consequences. The author took the recommendation.
The same helper, resumed (RUL-p808-2), recorded it and finished the plan. The plan's other decisions were decided
by the plan: they are in [the plan](../../records/plans/phase-8/wp8.11-the-results-file.md), not here.

Not asked again, as already ruled: that a project's results are one file, `results.yaml`, beside the project file
(WB-60); that a comparison is an entry of the tree's Data and the `comparisons/` folder goes (WB-54, WB-60); that
a variable is chosen from the library's list or typed as an expression, and evaluated by the library (WB-58); that
the file is Phase 8's, built before the tree of results (RUL-P7.1-1; RUL-P8.3-4); that every run in Data is put to
the author at the tree's design round (RUL-P8.3-2); and that today's workbench stays until WP8.13 (RUL-P8.3-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.11-1 | *Added 13 December 2026, at WP8.11's plan.* **A project's comparisons move into the results file when its results are first opened.** §5.3.5 says that from the results file's package a comparison file is read once into the tree's data and the `comparisons/` folder goes, and not at which moment; today's workbench, which stays until WP8.13 (RUL-P8.3-1), reads and writes those files on its Comparison screen, and the rebuilt workbench has no screen for the results file until WP8.12. Asked "When should a project's saved comparisons move into the new results file?", and offered the first opening of the project's results (*the recommendation*: a library package with no screen should change nothing a user sees before the screen that shows the new file exists), the project's opening with today's Comparison screen rewired to the results file, and the project's opening with that screen removed, the author chose "When results first open (Recommended)" | Opening a project moves nothing. The first read of a project's results, by the tree of results from WP8.12 or by a script through `Project.results`, reads each comparison file into the results file, with its two runs, quantity, view, colour map and range, and removes it; the folder goes once it is empty. WP8.11 changes no screen: today's workbench keeps its Comparison screen, the comparison item and `Project.runs`' three comparison methods until WP8.13 removes them with it. A comparison made in today's workbench after a project's move is read in at the next read of its results; until then that workbench shows the project with the comparisons made since. A new project holds no `comparisons/` folder | §5.3.5's sentence on the comparisons' move, in this commit; VER-109 (b), in this commit; the Phase 8 plan's WP8.13 entry, in this commit. Open: WP8.11's item 3 |
