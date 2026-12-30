---
id: REV-8.26-2
title: A form's labels do not explain their terms on hover
area: interface
severity: low
status: fixed
ruling: 'none; the author''s pin on WP8.26''s round 2, the card outline-form: a wish. Deferred to the project''s re-plan (RUL-8.19-4). Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.26-2: a form's labels do not explain their terms on hover

*Area:* interface. *Severity:* low. *Found:* WP8.26's digest, round 2, the card `outline-form`
([the record](../../design/reviews/2026-12-21-meso.md)).

The author kept the card and pinned Outline's form at *Isolevel*: "I wonder: perhaps each term can get an info box
when one hovers over it (dotted line under label or (i) symbol?), with a link to the manual/help page if relevant?"
As built, WB-72's glossary markers (`web/src/frame/Term.tsx`: a dotted underline, the meaning in a tooltip on hover,
the help's glossary opened at the entry on a press) mark terms in a field's help, a note and a hint, through the
field's `terms`, but never in its label: `FieldRow` in `web/src/frame/Form.tsx` draws `field.label` as plain text. The
glossary (`gui/web/glossary.py`) has no entry for *Isolevel*, *Smoothing* or the simplification's *Tolerance*, so even
a marked label would have nothing to show for them.

*Recommendation:* a package or chore the author asks for marks a label's term as a help's is (`Marked` over the
label with the field's `terms`), so that the label keeps its dotted underline and its meaning on hover, and adds a
link from the glossary's entry to the guide's section where one exists. It walks every suite's form for the
technical terms its labels name, writes their glossary entries, and then folds the rule into WB-72 in
`docs/design/workbench.md` and the GUI reviewer's checklist (RUL-p801-5). The changed form must keep REV-8.14-2's
fix in view, since both touch `Form.tsx`.

*Carried* (27 December 2026). The author deferred this to the project's re-plan (RUL-8.19-4). Help on a form's labels
opens with a design round, so it is not built at the close. The project's re-plan holds it next.

**Fixed** by WP0.1201's item 7 (WB-72, WB-119). A field's `term` names the glossary's entry that its label names, by the
case path in `gui/web/fields.py`'s `term_of`, and the box behind the (i) symbol holds the meaning and a link to the
guide's section. VER-142 (c) and (m) hold it.
