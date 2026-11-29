---
id: REV-16
title: A salt sweep regenerates an identical mesh at each concentration
area: performance
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-16 — A salt sweep regenerates an identical mesh at each concentration

*Area:* performance. *Severity:* low. *Found:* PR #42 (WP21), left for the author.

**Measured.** The stage-6 recipe key carries λ_D, so below 1.474 M, where the wall size it drives no
longer changes, each concentration of a sweep re-meshes an identical mesh. Warm starts are
unaffected.

**Resolved.** WP46 D2: `WallSize.key()` leaves λ_D out of the stage-6 key, so a salt sweep below the 0.05 nm ceiling shares one mesh; the manifest's `sizing` block keeps λ_D. Netgen's key golden is re-recorded.
