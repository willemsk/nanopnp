---
type: Ruling Record
title: "8.2 p932: Plain names for the workbench's titles, plot keys and commands, agreed 21 December 2026"
description: "Records the author's rulings at the chore of pull request 932: eight representative examples of the naming rule of REV-8.24-2, each deciding how a kind of title, key, axis or command is shortened across the workbench."
---

#### 8.2 p932: Plain names for the workbench's titles, plot keys and commands, agreed 21 December 2026

The chore folds the author's naming rule into the workbench's design (WB-127) and sweeps the workbench against it
(REV-8.24-2; RUL-p801-5). The rule comes from two digest marks: WP8.24's round 3, the card `differences` ("The
subtitles have the typical Claude phrasing again: For example, \"How they differ\" --> \"Differences\", or something
simple.") and WP8.14's round 3, the card `frames` ("Legends are too verbose (again a general remarknon how you name
things, features, and titles)"). Partway through the sweep the author asked: "Pull in 8 representative examples and
give me several options to choose from to ensure we agree on how things will be changed." The session put eight
examples to them in two `AskUserQuestion` calls of four questions each, every question offering a recommended option,
an alternative and leaving the text as it is. The author took the recommendation on five and chose otherwise on three
(RUL-p932-3, RUL-p932-4 and RUL-p932-8). The sweep applied each ruling to every string of its kind.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p932-1 | **A title of a section, form or table is the bare noun that names its contents** (recommended). *How they differ* becomes *Differences*, *How their numbers differ* *Numbers*, *Recorded quantities* *Quantities*, *Chains in the file* *Chains*, *Edit a residue* *New edit* and *Fetch by PDB ID* *PDB ID* | A table's rows and columns carry what the title no longer says | WB-127, in this pull request |
| RUL-p932-2 | **A note's title names its state in two or three words, and its line keeps the sentence** (recommended). *The solve was cleaned from the store* becomes *Solve removed*, *The model's file forms no case* *No case*, *The sweep does not plan* *Sweep refused* and *The loop would not load* *Loop not loaded* | Refusal and warning lines are unchanged | WB-127, in this pull request |
| RUL-p932-3 | **A counted title names its things in plain words, not the glossary's term** (*against the recommendation*, which was *3 deviations*). *3 settings away from the validated model* becomes *3 changed settings*, and *The outline fails 2 checks* becomes *2 failed checks* | The box's glossary link to *deviations* stays and explains the word *changed* | WB-127; WB-116's quoted title; in this pull request |
| RUL-p932-4 | **A run's menu keeps the partner a command acts with, without articles** (*against the recommendation*, which was the verbs alone). *Show this run* becomes *Show*, *Compare with the shown run* *Compare with shown*, *Overlay with the shown run* *Overlay on shown* and *Turn it in 3D* *Turn in 3D* | The menu still says which run a comparison or set takes | WB-127, in this pull request |
| RUL-p932-5 | **A plot's key names its curve, and an axis names its quantity and unit** (recommended). The RMSD key becomes *RMSD* and its axis *RMSD (nm)*, the section current's axis *current (pA)*, a two-point cut's axis *distance (nm)*, a section plot's axis *Potential, section average (V)* and the correction plot's axis *wall distance d (nm)*, in the workbench and the library's figure alike | The chart's accessible description keeps the longer wording; WP8.14's key (*Frames*, *Mean*, *Range*, *At the case's pH*, *Groups' pKa*) is unchanged | WB-127, in this pull request |
| RUL-p932-6 | **A plot or add command keeps its verb and object and drops the articles** (recommended). *Plot a map* becomes *Plot map*, *Plot along the axis* *Plot along axis*, *Plot over the sections* *Plot over sections*, *Plot the current against the bias* *Plot current against bias*, *Add a definition* *Add definition* and *Add a map of the shown run* *Add map* | Commands stay verbs, as every other command is | WB-127, in this pull request |
| RUL-p932-7 | **The frame's commands in its menus and palette are short verb phrases** (recommended). *Split the view to the right* becomes *Split right*, *Close the other views of the area* *Close other views*, *Maximise the area, or restore the areas* *Maximise or restore area*, *Show only the changed values in the tree and the form* *Show changed values only*, *Reset the layout* *Reset layout* and *Show the plugins* *Show plugins*, with the plugins' own commands (*Copy Python*, *Open in Marimo*, *Show console*) and the example plugin's | Hidden commands that no menu or palette lists keep their descriptive labels | WB-127; VER-102's and VER-112's quoted names; in this pull request |
| RUL-p932-8 | **A table title is shortened even where it spoke for a screen reader** (*against the recommendation*, which was *Legs' errors and tolerances*). Meso's conservation table is titled *Legs*, and the example plugin's commands become *List studies*, *Open summary* and *Plot Debye length* | A screen reader hears *Legs* and then each row's own text | WB-127, in this pull request |
