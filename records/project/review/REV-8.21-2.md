---
id: REV-8.21-2
title: A plot's copy and save tools gathered under one Export button
area: interface
severity: low
status: fixed
ruling: 'a design wish from WP8.21''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); the author asked that it be explored in a later package; settled by RUL-8.16-4 and built in WP8.16'
---

# REV-8.21-2: A plot's copy and save tools gathered under one Export button

*Area:* interface. *Severity:* low. *Found:* WP8.21's digest, round 2, the card `plot-strip`
([the record](../../design/reviews/2026-12-14-views.md)).

The author kept the plot's strip and wrote: "Log as a REV to address in a later WP: Explore if we can we combine
these icons into a single \"export\" button." The strip holds four icons after its table: *Copy CSV*, *Copy
LaTeX*, *Save PNG* and *Save SVG* (D10, `web/plugins/views/plot/view.ts`); a table has two of them, the equations
one, and a map and a molecule *Save PNG*.

**Deferred** to WP8.16, *the digests' wishes*: weigh one *Export* button opening a menu of the view's copies and
saves against the icons as they stand, for every view that has more than one, the menu reached by the keyboard
(WAI-ARIA's menu button) and each entry named as the icon is today; drawn for the author before it is built.

**Fixed** by WP8.16 (item 9). Asked at its plan, the author chose one *Export* button for a plot and for a table. It opens
a menu of the same entries, by a click or by the keys, and a view with one copy or save keeps its icon (RUL-8.16-4; WB-112;
VER-125 (i)).
