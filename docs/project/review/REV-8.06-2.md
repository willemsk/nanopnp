---
id: REV-8.06-2
title: Zoom and pan on a plot
area: interface
severity: low
status: deferred
ruling: 'a design wish from WP8.06''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1)'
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
