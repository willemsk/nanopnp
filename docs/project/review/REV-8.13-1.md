---
id: REV-8.13-1
title: A number box elsewhere than a form's field can still cut its value at its edge
area: interface
severity: low
status: fixed
ruling: 'fixed by the chore of PR 888 (RUL-p801-5; WB-120): kit.cjs''s cut mark measures every states file, and each number box it found holds seven figures'
---

# REV-8.13-1: A number box elsewhere than a form's field can still cut its value at its edge

*Area:* interface. *Severity:* low. *Found:* WP8.13's digest, round 4 of the frame, the card `range-cut`
([the record](../../design/reviews/2026-12-16-frame.md)).

The author marked the colour range's boxes `change` and wrote: "Widen. I've seen this in other places in the program
as well. How do other programs solve this problem?" WP8.13 fixed the case the card shows: beside its label, a form's
field now keeps a controls' column wide enough for a number of seven figures, a short unit and the reset's place, and
the label's column gives way in a narrow pane (`web/src/frame/frame.css`, `.np-FieldHead`). Other boxes keep widths of
their own and were not measured: a table's part (`.np-TablePart`, 4.5em), a table's cell (`.np-TableCell`, at least
2.5em), and the first field of a row of several (7em), as Study's values table and Physics' tables use them. Nothing
yet measures a box whose text is wider than the box.

*Recommendation:* a measure in `kit.cjs --phase frame` and the suites' states files that reports every input whose
`scrollWidth` exceeds its `clientWidth` with its value shown, run over every states file; then each place it finds sized
as the form's field now is, to hold a value at the chosen significant figures, in the package that next changes that
screen or a chore of its own.

*Fixed* by the chore of pull request 888 (RUL-p801-5; WB-120). `kit.cjs --phase frame` gained the `cut` mark: in each
state, theme and density it lists every box shown with a value whose `scrollWidth` exceeds its `clientWidth`, or which an
ancestor clipping sideways hides in part, and fails on a number or a list of numbers, or on a state that did not run
(`render_workbench.py --kit <r> --only cut`; with `--shots`, each shot's entry in `index.json` carries its list). Run over
the eight states files on `main`, it found two boxes: Study's sweep axis, `-0.05, 0.05` needing 70 px in 63 px, and the
name of an exposed value in Physics, `concentration` needing 88 px in 77 px. A table's cell, `.np-TableCell`, now keeps a
box of seven figures, a list of values grows with its text up to twenty figures, the column of a number or text box never
narrows below it nor the labels' column below its longest word, and the table scrolls sideways where the pane is
narrower (`FormTable.tsx`, `.np-TableBox`); a part of a row of several fields, `.np-TablePart`, likewise, and the first
field of such a row grows with a name. Run again on the branch, every states file passes, and no box is hidden by a
table's or a pane's edge. Two text boxes are still listed and do not fail: a project's path in the file dialog and a
variant's name beside its label in a 230 px pane, which scroll their text as a desktop text field does (WB-120). How
comparable programs handle it is in WB-120's row: they give the field the room its value needs.
