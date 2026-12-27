---
id: REV-8.19-7
title: A residue typed in Charge edit was once taken as another one
area: interface
severity: medium
status: deferred
ruling: 'none; found by the audit of WP8.19''s item 48. Deferred to the project''s re-plan by WP8.19''s build on 27 December 2026, under the author''s delegation and open to their change'
---

# REV-8.19-7: a residue typed in *Charge edit* was once taken as another one

*Area:* interface. *Severity:* medium. *Found:* the keys' walk of Molecular (K3) at WP8.19's item 48, on 27 December
2026, at `1b56aeb`.

*What was seen.* The walk goes to the box *Residue* of *Charge edit*, types "GLU 129", and presses the down arrow and
Enter with no pause. In one run of twelve, in the light theme, the box then held LYS 8. The other eleven
runs took GLU 129, the last two of them on the final code. A second audit ran on the machine beside the run that missed.

*What it could do.* A charge edit is added for the residue that the box holds. The box shows it, and so does the table of
edits after *Add*, but a user who looks at neither would change the charge of another residue, and so the solved field.

*What was tried.* The likely cause is that the arrow is pressed before the list is narrowed to what was typed, so that
Enter takes a residue of the whole list. It was not confirmed. Over a list of 301 names, in a component test that was not
kept, the same keys were sent 105 times: with the page's thread free, with it blocked for 30, 60 and 120 ms at a time,
and with the form read again every 10 to 60 ms meanwhile. Every one took the name typed. The molecule that draws beside
the real form was not part of that test.

*Recommendation:* send the same keys to the real screen some hundred times, with a second kit beside it, and keep the
list's options at the moment of the arrow. If the list is found not yet narrowed, take on Enter only an option whose name
holds the text typed (`web/src/frame/Form.tsx:SearchControl`).

*Carried* (27 December 2026). Deferred to the project's re-plan, since a fix without a failing test would be a guess.
WP8.19's build decided this and not the author, on the author's delegation. It is open to the author's change.
