---
id: REV-8.29-1
title: The (i) symbols and the names above their boxes stand in Sweep alone
area: interface
severity: low
status: fixed
ruling: 'RUL-8.29-5, RUL-8.29-6; its chore right after WP8.29''s merge'
---

# REV-8.29-1: the (i) symbols and the names above their boxes stand in Sweep alone

*Area:* interface. *Severity:* low. *Found:* WP8.29's digest, the cards `csv-place` and `row-name`
([the record](../../design/reviews/2026-12-23-sweep.md)).

The author asked for two rules on every screen: an explanation stands behind an (i) symbol by its control's name, and a
name stands above its box while the pane is narrow. WP8.29 builds both in the frame and turns them on by the form's
`tips` (`src/nanopnp/gui/workbench/forms.py:ServedForm`), which Sweep's form alone sets. Every other form still prints
its explanations under its controls and stands its names beside their boxes.

*Recommendation:* a chore right after WP8.29's merge, which the author chose (RUL-8.29-5). It draws every form as
Sweep's and removes `tips`, with the CSS rules it replaces (`frame.css`, the container rules at 280 and 400 px, and
`useLabelsAbove` where nothing needs it). A field's `hint` holds an explanation in some suites and a value in others, as
Meso's *Largest …*, Physics' *not set* and Analysis's default label: it sorts each, the explanation going into `help`
and the value staying in sight. It folds the two rules into `docs/design/workbench.md` (WB-79, WB-82, WB-119) and the
GUI reviewer's checklist (`.claude/agents/gui-reviewer.md`, rules 3 and 8), which settles the label rule of
[REV-8.26-3](REV-8.26-3.md) too, runs the kit over every states file, and shows the author those screens before its
merge (RUL-p801-5).

**Fixed** on 23 December 2026, in its chore. Every form draws each field's `help` behind an (i) symbol by its name, and
every name above its box under 400 px; `tips`, the rules at 280 px and `useLabelsAbove` are gone. The Settings window and
the dialogs that import a case and export a project take the (i) symbols too, as the author ruled. What an empty box stands
for counts as a value and stays in sight in `hint`, as do the largest value and *not set*. WB-79, WB-82, WB-119 and WB-120
and the GUI reviewer's checklist hold the rules.
