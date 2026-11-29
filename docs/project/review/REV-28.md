---
id: REV-28
title: The viewer renders every finished run eagerly
area: performance
severity: low
status: fixed
ruling: '[WP5.21](../../plans/phase-5/wp5.21-the-analysis-suite.md)'
---

# REV-28 — The viewer renders every finished run eagerly

*Area:* performance. *Severity:* low. *Found:* PR #32 (WP15).

**Measured.** Each finished run is rendered whether or not it is viewed.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T2): owned by the workbench's Analysis package, which draws a field when a tile opens it.

**Placed** (§8.2.31 AG1, 3 November 2026): WP5.21, the Analysis suite.

**Re-placed** (§8.2.34 AJ10, 5 November 2026): WP5.21, the Analysis suite.

**Fixed** in WP5.21: a run's scene is written only when a tile opens it, by a render child the tile asks (`gui/render.py:RenderRequest`), and a finished run renders nothing eagerly.
