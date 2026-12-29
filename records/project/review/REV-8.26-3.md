---
id: REV-8.26-3
title: A one-word label longer than its column is cut short by its box
area: interface
severity: low
status: fixed
ruling: 'none; the author''s pin and verdict on WP8.26''s round 2, the cards outline-form and label-cut, and the author''s answer on WP8.27''s round 1, the card label-cut: labels above their boxes, built in WP8.27, its chore after the merge'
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

*Recommendation:* the author has since ruled how a form makes room, on WP8.27's round 1, the card `label-cut`
([the record](../../design/reviews/2026-12-21-continuum-physics.md)): asked "How should the workbench's forms make room
for a label longer than its column? (WB-120, WB-103; REV-8.26-3)", the author chose "Labels above their boxes
(Recommended)". WP8.27 builds it in the frame: a form one of whose labels beside its box would run past its column
stands every label above its box (`useLabelsAbove` in `web/src/frame/Form.tsx`), so no label is renamed for its
length. After WP8.27's merge, a chore folds the rule into `docs/design/workbench.md` beside WB-120, amending WB-79's
"labels sit inline beside their controls" wherever the form is at least 220 px wide, and into the GUI reviewer's
checklist, and extends `kit.cjs`'s `cut` mark to a label wider than its column, run over every states
file (RUL-p801-5).

**Fixed** on 23 December 2026, in REV-8.29-1's chore, by the rule that replaced this one (RUL-8.29-6): a name stands above
its box under 400 px and beside it in a wider form, where a word wider than its column breaks. `kit.cjs`'s `cut` mark lists
a field's or a row's name that runs past its column or breaks inside a word, and fails on it.
