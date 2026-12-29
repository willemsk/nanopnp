---
id: REV-39
title: A case supplying inputs.profile gets no contour editor
area: interface
severity: low
status: fixed
ruling: §8.2.18 T2; WP5.17
---

# REV-39 — A case supplying inputs.profile gets no contour editor

*Area:* interface. *Severity:* low. *Found:* PR #48 (WP24).

**Measured.** The Geometry tab offers its contour editor only for a profile the pipeline extracts.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T2): owned by the workbench's Continuum package: the Contour tool opens on any profile, extracted or supplied.

**Placed** (§8.2.31 AG1, 3 November 2026): WP5.17, the Continuum suite.

**Re-placed** (§8.2.34 AJ10, 5 November 2026): WP5.17, the Continuum suite.

**Fixed** (WP5.17, items 9 and 12): *Pore geometry* edits the outline stage 4 built or the one the model supplies as
`inputs.profile`, and saves the edit as a continuum model that supplies it.
