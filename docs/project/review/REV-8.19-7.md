---
id: REV-8.19-7
title: A residue typed in Charge edit was once taken as another one
area: interface
severity: medium
status: fixed
ruling: 'none; found by the audit of WP8.19''s item 48 and fixed by its item 60, on 27 December 2026. The session carrying WP8.19 decided to try it before the release, under the author''s delegation and open to their change'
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

*The cause* (27 December 2026, WP8.19's item 60). The keys were not too fast for the list. LYS 8 was the residue that the
box already held, and the typed one was never taken. The box can be drawn empty, its held value following a moment
later. Where it takes the focus in between, the value is written into it unselected, with the caret behind it, so that the
keys give "LYS 8GLU 129". No name holds that text, so the list closes. The down arrow then opens the whole list at the held
residue, and Enter keeps it. Two things make the box empty at first: React Aria's combobox finds a choice's text only
after its first draw, and a form drawn from an earlier read has its value from the next one. A value read while a text is
typed replaced the text as well, by the same code.

*How it was seen.* On the real screen the walk's keys were sent 103 times with the machine free and 105 times beside a
second kit, and the list's options, its highlighted one and the box's text were kept at each key. None of the 201 tries
that reached the box missed, but in seven of them the box was still empty as it took the focus. In two shorter runs
before them, of 23 tries, the held value landed behind the caret twice; it was the residue typed, so nothing showed.
With the box given the focus in the draw that brings it, 6 of 12 tries left LYS 8 where GLU 129 was typed. With the fix,
and two other kits beside, none of 111 tries missed: 38 with the focus given so, and 73 by the walk's own keys.

*Fixed:* WP8.19's item 60, in `web/src/frame/Form.tsx:SearchControl`, and so for each box that finds its choice by typing:
*Residue* and Study's *Diff with*. The box holds its value from its first draw; a value read into a box that has the focus
and nothing typed is selected, as Tab selects it; and one read while a text is typed waits until the text is taken or
left. Three component tests, VER-125 (q), fail without it.

The guard recommended above was not built, because it would not have helped: Enter took no wrong option, it kept the held
one. One limit stays, by React Aria's design: a scroll of the form while a text is typed closes the list and puts the
held choice back.
