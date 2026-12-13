---
id: REV-8.09-2
title: Meso's work off the queue says neither its progress nor its answer
area: interface
severity: medium
status: fixed
ruling: 'RUL-8.09-4; found by K4''s walk of WP8.09''s Meso (item 10), at e25b91c; fixed in WP8.09 (item 10b): the properties pane''s one polite status says a note that appears or changes (`web/src/frame/Properties.tsx`)'
---

# REV-8.09-2: Meso's work off the queue says neither its progress nor its answer

*Area:* interface. *Severity:* medium. *Found:* WP8.09's walk of WCAG 2.2's A and AA criteria, 4.1.3 Status
Messages ([the walk](../../design/audit/wp8.09-criteria.md)).

A build is said by the bottom panel's status, "Queue: 1 running …", and its end there too. Meso's *Measure*,
*Seed from the map* and the deployed charge's drawing are not builds: each is a spawned process polled by
`Opened.later` (D12), whose progress and answer stand only as a note of the form, "Measuring the outline…",
"The outline fails 3 checks" with each check's title and place, "Drawing the deployed charge…"
(`gui/workbench/suites/meso.py:1166-1203,1264-1312`). A form's note is text, in no live region
(`web/src/frame/FormNote.tsx:18`). Walked on the pore's whole project: *Measure* pressed by Enter on an edit with
its last vertex on the axis; the measure ran and ended, and every `status`, `alert` and `aria-live` region of the
page read as before, "Vertex 156 at r = 0.05 nm …", "0 rows" and "Queue empty, 0 problems"; the three failed
checks stood in the form, and nothing said them. The deployed charge's drawing ends with the note gone and the
map drawn again, said by nothing. The focus, moved from *Measure* while it is held to *Vertex 156 of 156, r*,
does not reach the answer either. A user of a screen reader presses *Measure* and hears nothing.

The fix wants a rule of the frame, not of Meso alone: which of a form's notes are status messages. A note that
appears or changes while the form stands is one, and one polite `status` in the properties pane could say its tone,
title and first line, "Error: The outline fails 3 checks. The outline crosses itself: …"; or a served note could
say it is a status (`Note.live` in `workbench-api.d.ts`, `FormNote.live` in `forms.py`), the side marking the
measure's, the seed's and the drawing's notes, with a note at the drawing's end, "The deployed charge is drawn.".
Either reaches the frame, the plugin interface or every suite's forms, beyond a small edit.

*Recommendation:* the frame's one polite status per properties pane, saying a note that appears or changes in the
shown form after its first draw, its tone, title and first line, with the side adding the drawing's end; taken
by WP8.16, whose sweep words every suite's notes, or before it by the package that next touches the served
form.

*Fixed* by the author's ruling, RUL-8.09-4 (the design document's WB-96): "Fix all three here". The properties
pane keeps one `status` region, polite, which says each note that appears or changes in the shown form after its
first draw for its tool and item, its tone, its title and its first line; the first draw says nothing
(`web/src/frame/Properties.tsx`, `useNotesSaid`). *Measure*'s answer is said, "Error: The outline fails 3 checks.
…", and the deployed charge's drawing ends in a note, "The deployed charge is drawn."
(`gui/workbench/suites/meso.py`), which the status says. Tested by VER-102 (o) and VER-107 (h), (j); the walk's row
4.1.3 is walked again in item 10b.
