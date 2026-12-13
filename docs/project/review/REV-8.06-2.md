---
id: REV-8.06-2
title: Zoom and pan on a plot
area: interface
severity: low
status: deferred
ruling: 'a design wish from WP8.06''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); moved by RUL-P8.4-11 to WP8.21'
---

# REV-8.06-2: Zoom and pan on a plot

*Area:* interface. *Severity:* low. *Found:* WP8.06's digest, round 1, the card `electrolyte`
([the record](../../design/reviews/2026-12-09-physics.md)).

The author: "Should these plots also have controls for zooming, panning, etc?" `views:plot` has no toolbar: its
strip holds the table button alone, and WP8.05's digest kept the plot plain, "with its toolbar and hover label
gone" (the card `plot`, `keep`). The map has *Pan*, the zooms and *Fit* as Lucide's icons with tooltips
(WP8.05). A plot's zoom and pan, by the same strip and by the keys, with *Fit* to give back the whole range, is a
new design wish.

**Deferred** to WP8.16: put the strip's zoom, pan and fit for `views:plot` to the author with a drawn board, and
build what is chosen; the plot's table and its keys stay as they are.

The chore of pull request 801 made it a standing rule, on the author's answer "Rule now, build in WP8.16"
(RUL-p801-4; the design document's WB-85): every interactive plot gets zoom, pan and a reset to the whole range.
Until WP8.16 builds them, a review names a plot without them against this item.

**Moved** (RUL-P8.4-11, 13 December 2026): WP8.21, the shared views' second pass, where the workbench audit of that day repeats it ([the ledger](../../plans/phase-8/audit-ledger.md)).
