---
id: REV-8.18-2
title: The form's hidden status keeps the words of a note that has gone
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 35 (D9)
---

# REV-8.18-2: the form's hidden status keeps the words of a note that has gone

*Area:* interface. *Severity:* low. *Found:* WP8.18's walk of the WCAG 2.2 criteria
([the walk](../../design/audit/wp8.18-criteria.md)), on *Equations* in a browser. The code,
`web/src/frame/Properties.tsx`, is older than the package, and every suite's form shares it.

The pane of the form says each new or changed note in one hidden `status`, for a screen reader (WB-96; VER-102 (o)).
Nothing clears that status. Taking Advection out of a model whose study solves in steps puts "Study blocked" there; once the term is
back and the note has left the form, the status still holds the words, while the line *Queue* says "0 problems". Someone
who reads the page with a screen reader finds a problem that no longer exists. A person who sees the screen notices
nothing.

`useNotesSaid` calls `say` only where a note is new or changed, and never where one leaves. From the code, not from a
run, two more cases follow: the words stay when another item or tool is chosen, and a note that leaves and comes back with
the same words is not said the second time, because the status's text does not change.

*Recommendation:* a chore that empties the status when the note it said leaves the form and when the form is another
item's or tool's, with a component test of the three cases beside VER-102 (o)'s.

*Fixed:* WP8.19's item 35. `useNotesSaid` empties the status where a note it said leaves the form, where the form's read
is refused, and where the form becomes another tool's or item's. Three component tests stand beside VER-102 (o)'s.
