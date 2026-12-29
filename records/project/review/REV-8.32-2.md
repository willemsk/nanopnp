---
id: REV-8.32-2
title: The shared model's note counts a sweep's points among its finished runs
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 35 (D9)
---

# REV-8.32-2: the shared model's note counts a sweep's points among its finished runs

*Area:* interface. *Severity:* low. *Found:* WP8.32's review
([the report](../../code_reviews/wp8.32-2.md), finding 16), in `src/nanopnp/gui/web/tree.py`.

The shared model's note counts a sweep's points among its "finished runs", where the tree and the map count a study's
own runs. Each count is the one its clause names (WB-139; VER-120 (c)).

*Recommendation:* keep the count, and have the note say that points of sweeps are among them.

*Fixed:* WP8.19's item 35. The count stays, and the note's line ends "out of date, each point of a sweep counted."
