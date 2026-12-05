---
id: REV-8.01-2
title: K4 reads as a pass on the routes used; by its text it misses on mesh3d
area: interface
severity: medium
status: open
ruling: none; found by the review of WP8.01 ([wp8.01](../../code_reviews/wp8.01.md), finding 20); the author rules it at the verdict
---

# REV-8.01-2: K4 reads as a pass on the routes used; by its text it misses on `mesh3d`

Found by the review of WP8.01. The Phase 8 plan registers K4 as "Each A and AA criterion is pass or not applicable,
with its evidence". The walk ([criteria.md](../../design/trial/criteria.md)) reads 37 pass, 1 fail (1.4.5) and 17 not
applicable. 1.4.5 fails on the `mesh3d` route, which every map offers as "Triangles", and D4 chose no route, since
none passed C1 and C2. The author's choice to "fix all the rule allows" left that fail as measured; no record rules
that K4 passes. Counting it "pass on the routes used" argues a mark after its number is known (RUL-P8.2-13). By its
text fourteen of the seventeen marks pass, and the report now says so.

*Recommendation:* rule it at the verdict, by one of two:

1. K4 misses on `mesh3d` alone, fourteen pass, and the fix is that route's: WP8.02's renderer, or the route dropped,
   as RUL-P8.2-12 puts a library's gap.
2. A route no mark chose is outside K4: record that as a ruling of WP8.01's record, and cite it in the report.
