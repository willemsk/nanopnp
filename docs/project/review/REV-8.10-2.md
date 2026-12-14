---
id: REV-8.10-2
title: The workbench's layouts tuned across screen sizes and resolutions
area: interface
severity: low
status: fixed
ruling: 'a design wish from WP8.10''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); moved by RUL-P8.4-11 to WP8.20, which tunes the frame from 700 to 2560 px and shows it at five widths on its digest (D1, D4, D13)'
---

# REV-8.10-2: The workbench's layouts tuned across screen sizes and resolutions

*Area:* interface. *Severity:* low. *Found:* WP8.10's digest, round 1, the card `runs-600`
([the record](../../design/reviews/2026-12-12-study.md)).

The card asked whether Runs is usable in a page 600 px wide, where the frame's regions stand in one column and Runs'
three views open as tabs of one area (WB-96). The author kept it: "This is a good first step. We can revisit this at
a later stage when we optimize for all sorts of resolutions and screen sizes." Today the frame stacks its regions
below 960 px (RUL-8.04-5) and a view area under 640 px opens its beside views as tabs (RUL-8.09-4); each suite was
shot at 1440 by 900, at 2560 by 1440 and, from WP8.10, once at 600 px, and no layout is tuned between them.

**Deferred** to WP8.16: one pass over every suite's layouts at the sizes and the pixel densities a user meets, from
a narrow page to a large screen, each shot and judged by the author on a digest; the stacking and the tabs stand
until then.

**Moved** (RUL-P8.4-11, 13 December 2026): WP8.20, the frame tightened and made robust, where the workbench audit of that day repeats it ([the ledger](../../plans/phase-8/audit-ledger.md)).

**Fixed** by WP8.20 (D1, D4, D13). The frame now has three layouts by the window's width. From 960 px Wireframe A
stands: a 52 px suite bar, the panes opening at 188 and 230 px and drawn narrower, the properties to 200 px and then
the tree to 160 px, so that the views keep 420 px, and wider than 1440 px growing with the window, 334 and 409 px at
2560 px, as the author marked the digest's wide screen; either pane folds, and *Focus* folds both and the bottom panel.
From 768 to 960 px a button at the suite bar's head opens the tree and the properties in a drawer over the views
(RUL-P8.4-5), and below 768 px the regions stack as before (WB-73), where Runs' views still open as tabs (WB-96).
Every size is in CSS pixels, so a screen of higher pixel density draws the layout of its width in CSS pixels; a
2560-pixel screen at twice the density shows the 1280 px layout. The kit's second run at `b1bd7d8` measured the
view area at 802 px at 1280 by 800, 1,228 px in *Focus*, 848 px in the drawer's layout at 900 px and 700 px stacked
(`docs/design/audit/wp8.20.json`), with K1 to K3 and K11 met in every suite's states. WP8.20's digest shows each
suite at 700, 900, 1280, 1440 and 2560 px for the author's judgement; its marks
([the record](../../design/reviews/2026-12-14-frame.md)) kept the three layouts and grew the panes on a wide screen.
