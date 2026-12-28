---
id: REV-8.12-7
title: Each drawing lists its own materials; a material system of its own is wanted
area: interface
severity: low
status: deferred
ruling: 'none; the author''s direction on WP8.12''s round 2, the card revolved: a material system brainstormed with the author and built in a package of its own. Deferred to the project''s re-plan (RUL-8.19-4); placed by RUL-p1144-11, 28 December 2026: the standalone polish package of the review items with no owning phase'
---

# REV-8.12-7: Each drawing lists its own materials; a material system of its own is wanted

*Area:* interface. *Severity:* low. *Found:* WP8.12's digest, round 2, the card `revolved`
([the record](../../design/reviews/2026-12-16-analysis.md)).

The author marked the revolution `change` and wrote: "The way the materials are organised now does not seem
scalable. I think we need to brainstorm on a proper \"material\" system, which can go to its own WP." As built in
WP8.12's item 9, the revolution's plot group lists each material's look in its own form: *Electrolyte, opacity*,
*Protein, opacity*, *Membrane, opacity*, *Fluid's boundary, opacity* and *Fluid's boundary, colour*
(`gui/workbench/suites/analysis.py`, `views:revolved`). A material's look is set per plot group rather than once
for the project, so a new material or a new property of one (a texture, round 1's request) adds a row to every form
that draws it, and nothing makes a material look the same in two views.

Round 1's rule on materials, that every drawing may make a material (semi)transparent, draws it smoothly at its
edges, and colours a material the field does not map, keeps its own follow-up chore
([round 1's record](../../design/reviews/2026-12-15-analysis.md); RUL-p801-5).

*Recommendation:* a package of its own, added by `/np-plan amend 8` once the author asks for it, that opens with a
design round brainstorming a material system with the author (where a material's look is set once, how a view
overrides it, and how the model's domains name their materials), then builds the chosen system into the shared views.

*Carried* (27 December 2026). The author deferred this to the project's re-plan (RUL-8.19-4). A material system opens
with a design round, so it is not built at the close. The project's re-plan holds it next.
