---
id: REV-8.26-3
title: A one-word label longer than its column is cut short by its box
area: interface
severity: low
status: open
ruling: 'none; the author''s pin and verdict on WP8.26''s round 2, the cards outline-form and label-cut: this screen mended, the rest not yet planned'
---

# REV-8.26-3: a one-word label longer than its column is cut short by its box

*Area:* interface. *Severity:* low. *Found:* WP8.26's digest, round 2, the cards `outline-form` and `label-cut`
([the record](../../design/reviews/2026-12-21-meso.md)).

The author pinned "Text is clipped" on Outline's *Simplification* and marked the card asking whether to wrap it
"mend it another way". In a form 232 px wide, a field's label stands in a column of two fifths of the row, about 70
px, beside its control's column, which keeps room for seven figures, a unit and the reset (`.np-FieldHead` in
`web/src/frame/frame.css`). A label of several words wraps; a single word longer than the column runs under its box.
WP8.26 renamed Outline's label *Tolerance*, which fits. The same cut stands on Molecular's View, whose *Background*
runs into its box (seen in WP8.14's round 3 and not marked then), and the walk cannot find others: the kit's `cut`
mark measures a box's value against its box, never a label against its column.

*Recommendation:* a chore extends `kit.cjs`'s `cut` mark to a label wider than its column, runs it over every states
file, and renames each label it lists with a shorter plain noun (WB-52, WB-127), without wrapping it, as the author
asked here. It then folds the rule, a label stands whole beside its box, into `docs/design/workbench.md` and the GUI
reviewer's checklist (RUL-p801-5).
