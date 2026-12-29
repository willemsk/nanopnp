---
type: Ruling Record
title: "8.2 7.18: A field's name in the physics model, agreed 2 December 2026"
description: "Records the author's rulings at WP7.18's plan: a physics model's names for its solved fields are written in the physics block of any case file or physics model file, and a formula over two runs whose names differ is written in the first run's names."
---

#### 8.2 7.18: A field's name in the physics model, agreed 2 December 2026

Rulings by the author on 2 December 2026, at `/np-plan wp 7.18` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9), committed as `b56f601` on the code at `2b8f851`, which put two
questions in one round, each with its options, their consequences and a preview. The author answered each with the
recommendation and chose Opus 5.5 at high effort for the helper that finished the plan (RUL-p683-1). The plan's
other decisions were decided by the plan or settled by §5.3.1 and §8.2.7 G6: they are in
[the plan](../../records/plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md), not here.

Not asked again, as already ruled: that a field's name is set in the physics model, before the solve, and carried
by every run and formula of the model (RUL-7.05-4; RUL-P7.2-1); that a name changes no stage key (RUL-P7.2-1); that
a formula names a field by its stored key less its unit suffix where no name is set (RUL-7.05-1); and that the
results file and its screens are Phase 8's (RUL-P7.1-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.18-1 | *Added 2 December 2026, at WP7.18's plan.* **A physics model's names for its fields are written in the physics block of any case.** RUL-7.05-4 names the physics model's file, "such as `names: {potential: V}`", and leaves open a case written as one file, with no model file. Asked "Where may a physics model's own names for its fields be written?" and offered "In the physics block, any case" (*the recommendation*: a model file holds the keys its kind owns, so import, a study's split, the workbench's write and the run's own case file need no new rule) and "Only in a model's own file", a header key beside `exposes:`, the author chose "In the physics block, any case (Recommended)" | `physics.names` is a key of the case schema, a table from the name the library gives a solved field to the model's name, owned by the physics model: written in a physics model's file or in any case file's `physics:` block, and a study's value replaces its model's table whole as an override. The case file's format becomes `nanopnp/case/v0.8` and the physics model's `nanopnp/physics-model/v0.8`; a `v0.6` document reads as its upgrade. The case document's own key leaves the table out, so a renamed case keys as its twin; the run carries the table in its `case.yaml` | §5.3.1's NOTE on `physics.names`, its NOTEs on the schema's identifier and on `models:`, IF-03 and VER-47, in the finished plan's commit; VER-93. Open: WP7.18 |
| RUL-7.18-2 | *Added 2 December 2026, at WP7.18's plan.* **A formula over two runs whose names differ is written in the first run's names.** RUL-P7.2-1 left the rule to this plan: two runs whose models name a field differently share no formula without one. Asked "How are two runs compared when their physics models name the fields differently?" and offered "First run's names" (*the recommendation*: a comparison matches the stored fields, which keep their keys, and only a formula reads a name), "Refuse until they agree" and "The library's names", the author chose "First run's names (Recommended)" | A formula over a pair is written in the first run's names, and the second run is read under them: the library reads any run under another run's table, its own by default. A difference of two runs' fields matches the stored keys, as today, and is unchanged. The tree's comparisons over a pair and a sweep are Phase 8's | §3.1's NOTE on a definition over a solved run, in the finished plan's commit; VER-93. Open: WP7.18 |
