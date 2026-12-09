---
id: REV-8.05-2
title: An outline that keeps rules while a corner is dragged needs a 2D constraint solver
area: interface
severity: low
status: deferred
ruling: 'the author, 8 December 2026: "Edges follow now, solver later (Recommended)". The edges follow in WP8.05 item 10; the solver waits for the first suite whose outlines keep rules: WP8.09, Meso, as WP8.07''s plan places it'
---

# REV-8.05-2: An outline that keeps rules while a corner is dragged needs a 2D constraint solver

*Area:* interface. *Severity:* low. *Found:* WP8.05's digest, round 1, the card `clip-vertex`
([the record](../../design/reviews/2026-12-08-views.md)).

The author asked that an outline's lines follow its corner while it is dragged, with a constraint solver only
where a suitable package exists. The map's outline is a list of independent points, so the two edges at the
dragged corner follow from the corner alone: item 10 draws them from the marks while the scene's own outline
is hidden (`Marks.vertices.closed` and `layer`). A solver is needed only where an outline keeps rules while it
moves: a corner held on the axis, a membrane's face kept level, two edges kept at one length. The views carry
no such rule, and no suite states one yet.

A package exists: `@salusoft89/planegcs` 1.3.0 (5 October 2026), FreeCAD's 2D constraint solver built to
WebAssembly, about 0.9 MB unpacked, under the LGPL-2.0-or-later, which CON-09 admits as an unmodified
separate file.

**Deferred** (the author, 8 December 2026): to the first package whose suite edits an outline that keeps
rules, Continuum's, WP8.07, else Meso's, WP8.09. That package states its rules, measures the solver against
them and decides whether it is bundled; the map's vertex write takes its result.

**Placed** (WP8.07's plan, D11, 9 December 2026): WP8.09, Meso's move. Continuum's Region edits no outline in the
rebuilt workbench: each grip is one number, a face's z, the reservoir's radius or a pore's radius, which the server sets
exactly, so no rule binds an outline there and the solver is not bundled with WP8.07.
