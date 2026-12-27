---
id: REV-8.32-1
title: Back from a cell opened on the project map lands on the study's Overview
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 36 (D9)
---

# REV-8.32-1: Back from a cell opened on the project map lands on the study's Overview

*Area:* interface. *Severity:* low. *Found:* WP8.32's review
([the report](../../code_reviews/wp8.32-2.md), finding 15), in `web/src/frame/places.ts`.

*Back* from a cell opened on the project map lands on the study's *Overview*, not on the map. VER-120 (i) asks for
the item, the suite and the tool, which it gives.

*Recommendation:* a chore that keeps the view in front in each place.

*Fixed:* WP8.19's item 36. A place holds the view in front (`web/src/frame/places.ts`), and *Back* brings it forward, the
map opened again where it was closed. A step between the map and an item's view in one suite is a place too, since the
four other parts of the place may be the same on both; another tab of the same views is none.
