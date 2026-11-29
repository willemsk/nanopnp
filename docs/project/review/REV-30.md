---
id: REV-30
title: The viewer's scene is written twice
area: performance
severity: low
status: fixed
ruling: '[WP5.21](../../plans/phase-5/wp5.21-the-analysis-suite.md)'
---

# REV-30 — The viewer's scene is written twice

*Area:* performance. *Severity:* low. *Found:* PR #32 (WP15).

**Measured.** The scene file is written twice per render.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T2): owned by the workbench's Analysis package, which writes each scene once and serves it.

**Placed** (§8.2.31 AG1, 3 November 2026): WP5.21, the Analysis suite.

**Re-placed** (§8.2.34 AJ10, 5 November 2026): WP5.21, the Analysis suite.

**Fixed** in WP5.21: the render child writes each scene once, `scene-<field>[-<range>].json` in the run's `viewer/`, and the server serves that file to the host page, which fetches it (VER-44's restated NOTE).
