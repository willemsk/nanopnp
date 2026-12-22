---
id: REV-8.32-1
title: Back from a cell opened on the project map lands on the study's Overview
area: interface
severity: low
status: open
ruling: 'none; left by WP8.32''s review, finding 15'
---

# REV-8.32-1: Back from a cell opened on the project map lands on the study's Overview

*Area:* interface. *Severity:* low. *Found:* WP8.32's review
([the report](../../code_reviews/wp8.32-2.md), finding 15), in `web/src/frame/places.ts`.

*Back* from a cell opened on the project map lands on the study's *Overview*, not on the map. VER-120 (i) asks for
the item, the suite and the tool, which it gives.

*Recommendation:* a chore that keeps the view in front in each place.
