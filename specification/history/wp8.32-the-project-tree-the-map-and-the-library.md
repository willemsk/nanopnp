---
type: Ruling Record
title: "8.2 8.32: The project tree, the map and the Library, agreed 22 December 2026"
description: "Records the author's rulings at WP8.32's plan: the Library's table says what each model is in a line nanopnp writes from its values; a project map wider than the window scrolls sideways with its stage names pinned; and the chooser behind Change… has the board's three columns."
---

#### 8.2 8.32: The project tree, the map and the Library, agreed 22 December 2026

Rulings by the author on 22 December 2026, at `/np-plan wp 8.32`, carried by `/np-carry`. The author chose Fable 5.2
at high effort for the plan's draft, the recommendation, for the package's signals (§8.2.56 BF9; RUL-p927-2), lanes
where they pay (RUL-p722-1), and Opus 5.6 at high to finish it (RUL-p683-1). The plan's decisions were drafted and
grounded on the code at `d48f5f2` by the draft's helper, which handed back three questions, the three the Phase 8
plan's open decision 15 left to this plan (RUL-P8.6-3), each with its options, their consequences and a preview; the
carrying session put them to the author in one call and returned the answers unchanged, with no free text. The author
took the three recommendations.

Not asked again, as already ruled: what the project tree holds, what a row does and *Back* (WB-132, WB-133); the
Library suite, the chooser, the three sources and the fork (WB-134 to WB-136); the unused models (WB-137); the map at
the project's name (WB-138); and the marks, the tidy, the update's list and the matrix (WB-139). Decided by the plan and
told to the author in the round's brief, with no objection: *Overview* is the study's own row; *Back* is Alt+Left; the
map is one view of Study's plugin and draws no line; a cloned study shares its three models and copies its sweep, not
its runs; the boards' pictures of models are left out; *Matrix* is a tab beside *Models*; the command line reads the
setting for the library's folder too; and *Run all not run* is left to WP8.28.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.32-1 | *Added 22 December 2026, at WP8.32's plan.* **The Library's table says what each model is in a line nanopnp writes.** Asked "What should the Library's table say about each model beside its name? Today no screen lists your models together, and a model has only its name and its values: no title and no description. The board you preferred (D) drew five columns, Model, What it is, Used by, State and Source, and what the column 'What it is' holds was left to this plan (open decision 15).", and offered a line nanopnp writes (*the recommendation*), a note the user writes with nanopnp's line where there is none, and both in two columns, the author chose "A line nanopnp writes (Recommended)", with its preview as written | The table has the five columns *Model*, *What it is*, *Used by*, *State* and *Source*. *What it is* is written from the model's values at each read and stored nowhere: for a physics model its equations, salt and concentration; for a continuum model what it is built on and its mesh size; for a molecular model its structure and pH; for a fork its source and how many values it changes. The chooser's list and the map's cells show the same line. A model file gains no key | WB-134, in this commit; VER-120 (e), in this commit; the Phase 8 plan's open decision 15, in this commit |
| RUL-8.32-2 | *Added 22 December 2026, at WP8.32's plan.* **A project map wider than the window scrolls sideways.** Asked "How should the project map show a project with more studies than fit across the screen? Today there is no map. The board (B) drew three studies, each a column; at the workbench's usual width of 1440 px about four columns fit beside the tree and the properties, and at 1280 px about three. Larger projects were left to this plan (open decision 15).", and offered scrolling sideways (*the recommendation*), narrow columns with the open study wide, and only the studies that share a model, the author chose "Scroll sideways (Recommended)", with its preview as written | Every study keeps a full column; the map scrolls sideways, the stage names pinned at its left and the open study's column scrolled into view; a model shared by studies far apart is a cell in each, with the link mark | WB-138, in this commit; VER-120 (j), in this commit; the Phase 8 plan's open decision 15, in this commit |
| RUL-8.32-3 | *Added 22 December 2026, at WP8.32's plan.* **The chooser behind *Change…* has the board's three columns.** Asked "How should the window behind Change… be laid out? Today a study's models are picked from three plain lists of names in Study setup, which say nothing about each model and offer only this project's. You ruled a chooser over the whole library that shows how each candidate differs from the model in use (board E); its layout was left to this plan (open decision 15).", and offered three columns, as the board (*the recommendation*), and two columns with the sources as headings, the author chose "Three columns, as the board (Recommended)", with its preview as written | The window is about 900 px wide. At the left stand *Everywhere*, *This project*, *My library* and *Shipped*, each with its count; in the middle the chosen source's models under *Find*; at the right only the values that differ, each with the value in use and the candidate's. Its buttons are *Cancel* and *Copy in and use*. A long name is cut and read whole in its tooltip | WB-134, in this commit; VER-120 (k), in this commit; the Phase 8 plan's open decision 15, in this commit |
