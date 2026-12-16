---
id: REV-8.13-1
title: A number box elsewhere than a form's field can still cut its value at its edge
area: interface
severity: low
status: open
ruling: 'none; the author''s direction on WP8.13''s digest, round 4 of the frame, the card range-cut: widen, as other programs do, in every place it happens'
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
