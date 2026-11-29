---
id: REV-63
title: The protonation stage walked through meshing
area: performance
severity: low
status: fixed
ruling: '[WP38](../../plans/phase-4/wp38-io-split.md)'
---

# REV-63 — The protonation stage walked through meshing

*Area:* performance. *Severity:* low. *Found:* PR #55 (WP27); verified open at `5559c7e`.

**Measured.** Protonation declares `case` and `structure` as its inputs, yet
`selected_stages(resolved, 'protonation')` on example 07 walks density, symmetry, contour, region
and mesh first, because the walk runs in registration order (WP36).

**Resolved.** WP38 D11: a walk to a stage runs its transitive input closure, so example 07's walk
to `protonation` is `case`, `structure`, `protonation`. Each stage is handed only the inputs it
declares, and `validation.modularity.undeclared_reads` finds a read the declaration misses (VER-64).
