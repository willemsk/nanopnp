---
id: REV-0.1299-1
title: "A plot saved as SVG names Inter but does not carry it"
area: interface
severity: low
status: open
ruling: 'none; finding 13 of [code review wp0.1299-2](../../code_reviews/wp0.1299-2.md)'
---

# REV-0.1299-1: a saved SVG plot does not carry its typeface

Owner: Phase 12, the open phase.

A plot's *Save* writes an SVG whose text names Inter and holds no copy of it (`web/plugins/views/plot/view.ts`). A
program on a machine without Inter draws the text in the next font of the list, so the lettering differs from the
screen's. The PNG is not affected, because it is drawn while the SVG carries Inter.

*Recommendation.* Keep the file as it is. Carrying the font would add about 470 kB to each file, and a drawing program
that edits the SVG does not read a font from it.
