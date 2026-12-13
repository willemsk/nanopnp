---
id: REV-8.10-2
title: The workbench's layouts tuned across screen sizes and resolutions
area: interface
severity: low
status: deferred
ruling: 'a design wish from WP8.10''s digest, a review item for WP8.16 (RUL-P8.3-5; RUL-8.04-1); moved by RUL-P8.4-11 to WP8.20'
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
