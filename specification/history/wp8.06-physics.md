---
type: Ruling Record
title: "8.2 8.06: Physics, agreed 8 December 2026"
description: "Records the author's rulings at WP8.06's plan: a suite's tools stand as rows under each of its items in the project tree; an exposed value keeps its short name, an identifier, and every list shows its field's label first; and Exposed values lists its values as one box of rows, its view a table."
---

#### 8.2 8.06: Physics, agreed 8 December 2026

Rulings by the author on 8 December 2026, at `/np-plan wp 8.06`, carried by `/np-carry`. The author chose Fable
5.2 at high effort for the plan (§8.2.56 BF9) and lanes where they pay (RUL-p722-1), which the plan's estimate
splits in two. The plan's decisions were drafted and grounded on the code at `d020a6d` by the plan's first
helper, which handed back three questions; the main session put them to the author in one call, each with its
options, their consequences and a preview, and the author took the three recommendations. A second helper, on
Opus 5.5 at high effort, recorded them. The plan's other decisions were decided by the plan: they are in
[the plan](../../docs/plans/phase-8/wp8.06-physics.md), not here.

Not asked again, as already ruled: that the properties pane shows the form of the item selected in the tree, and
that the selection and the views are linked both ways (WB-67); that a field of several boxes is one box with
shaded rows (WB-47); that Molecular and Continuum each have an Exposed values tool as Physics has (WB-48); that an
exposed value's name is an identifier (§5.3.1's NOTE on model files); that a suite's screen beside today's is
judged on a digest (RUL-P8.3-5); and that today's workbench is not the reference for the rebuilt one's look
(RUL-8.04-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.06-1 | *Added 8 December 2026, at WP8.06's plan.* **A suite's tools are rows under its items in the tree.** Asked "Where should a suite's tools stand in the new workbench?", since the frame's rulings say the pane shows the selected item's form but not where a suite's several tools stand, and offered rows under the model in the tree (*the recommendation*: it is the frame's own way, the tree selects and the pane shows one form), tabs at the head of the properties pane, and all the tools stacked in the pane as today, the author chose "Rows under the model in the tree (Recommended)", with its preview as written | In the rebuilt workbench each item of the shown suite's kind has, under it in the tree, a row per tool of that suite: for a physics model Equations, Electrolyte, Conditions, Variable names and Exposed values. Selecting a row shows that tool's form alone in the properties pane and brings its views forward; the item's own row stands for its first tool. A link to a field selects the row of the tool that holds it. Every suite that moves after Physics, WP8.07 to WP8.10, stands its tools this way | WB-75; ADR-004's *Plugins*. Added 8 December 2026. Open: WP8.06's item 3 |
| RUL-8.06-2 | *Added 8 December 2026, at WP8.06's plan.* **An exposed value keeps its short name, and the lists show its label first.** Asked "What should an exposed value first be called?", since its name must be an identifier, `size_scale`, while the critique asks for the field's label, *Size scale* (REV-262's first question), and offered the short name kept with the field's label shown first (*the recommendation*: no file and no rule changes), a name of words, which changes the rule, and a name asked for when the value is exposed, the author chose "Short name kept, label shown first (Recommended)", with its preview as written | A value exposed is named after its leaf, as today, and keeps §5.3.1's rule; each list that shows it, Exposed values in each suite and Study setup's list, shows the field's label first and the name beside it. No model file changes | WB-76. Added 8 December 2026. Open: WP8.06's item 5; Study setup's list, WP8.10 |
| RUL-8.06-3 | *Added 8 December 2026, at WP8.06's plan.* **Exposed values lists its values as one box, and its view is a table.** Asked "How should Exposed values show its list?", since today's tool draws three boxes a value and a table, and WB-48's "the list as the Study suite shows it" may mean Study setup's rows (REV-262's second question), and offered a table in the view with the list as one box (*the recommendation*: every tool then has a view, and the box follows WB-47), Study setup's own rows, read-only, in the pane, and the list as today, the author chose "Table in the view, list as one box (Recommended)", with its preview as written | Exposed values' form lists the values as one box of shaded rows (WB-47), a row a value under its field's label, holding its name, *From*, *To* and *Stop exposing*; its view is a table of each value's name, the model's value, its unit and its range. Molecular's and Continuum's Exposed values, WP8.07 and WP8.08, take the same form and view | WB-77. Added 8 December 2026. Open: WP8.06's items 5 and 6 |
