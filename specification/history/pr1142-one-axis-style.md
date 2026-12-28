---
type: Ruling Record
title: "8.2 p1142: One axis style, plain titles and few mentions of COMSOL, agreed 28 December 2026"
description: "Records the author's rulings at the chore of pull request 1142: round ticks on every documentation figure, a plain title for the page on the equations, and COMSOL left out of the guide to stabilisation."
---

#### 8.2 p1142: One axis style, plain titles and few mentions of COMSOL, agreed 28 December 2026

The chore closes the follow-ups of WP0.1127. The author's marks on that package's digest (`docs/design/reviews/2026-12-28-explainers.md`)
state rules for the axes of the interactive pages, for headings and for naming COMSOL, and left open how far the first
reaches and what two sentences become. The session put each to the author with `AskUserQuestion`, the first with the three
documentation figures that have axes drawn both ways.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1142-1 | *Added 28 December 2026.* **The interactive pages' axis rules hold for every documentation figure.** Asked "Should the axis rules you asked for on the two interactive pages now hold for every documentation figure?", and offered round ticks everywhere (*the recommendation*), round ticks with the end values also written on the drawing, and the figures as they were, the author chose "Round ticks everywhere (Recommended)" | "Meaningful values", the choice of 27 December 2026, is replaced. `correction-curves`, `epnpns-vs-pnp` and `axisymmetric-domain` have round, regular ticks and end ticks, and no longer write the exact end values, such as 2.64 for the viscosity at the wall. `sweep-waves`, whose grid has no axis lines, states its units in the titles alone. The workbench's plots and views follow from the next change of each | *Axes* in `docs/design/figures.md`; WB-161; the thirteenth rule of `.claude/agents/gui-reviewer.md`; in this pull request |
| RUL-p1142-2 | *Added 28 December 2026.* **The page *The equations at work* is called *Equations and current*.** Asked "Should the interactive page "The equations at work" keep its title?", and offered keeping it (*the recommendation*) and *Equations and current*, the author chose "Equations and current" | The page, its menu entry and the links to it carry the new title, and its address stays. A comment in `docs/explainers/equations.yaml`, which no reader sees, keeps the old one until the next computation of the data | *Headings* in `.claude/rules/user-docs.md`; in this pull request |
| RUL-p1142-3 | *Added 28 December 2026.* **The guide to stabilisation no longer names COMSOL.** Asked "May the guide to stabilisation modes still name COMSOL?", and offered leaving the name out (*the recommendation*) and keeping it, the author chose "Leave it out (Recommended)" | `docs/guide/stabilisation.md` says that the original model was solved with streamline and crosswind stabilisation, and links to its settings and its report | *Naming COMSOL* in `.claude/rules/user-docs.md`; in this pull request |
