---
id: REV-09
title: A driver clamp under the ionic-strength driver is never logged
area: physics
severity: medium
status: fixed
ruling: '[WP41](../../plans/phase-4/wp41-accuracy-fixes.md)'
---

# REV-09 — A driver clamp under the ionic-strength driver is never logged

*Area:* physics. *Severity:* medium. *Found:* This register's sweep of PR #13 (Phase 0
consolidation), verified at `5559c7e`.

**Measured.** `report_clamp_activations` (`materials/electrolyte.py`) logs per-species clamps on the
premise that the driver it returns never exceeds the validity limit. Under the opt-in
`ionic_strength` driver, `I = ½ Σ zᵢ² cᵢ`: for CaCl₂ at 2 M Ca²⁺ and 4 M Cl⁻ no species exceeds 5.3
M, but `I = 6 M`. The correction model clamps the driver (`materials/models.py`, PHY-13 holds), and
no clamp is logged, against §5.1's stage-8 test target. No shipped parameter file is multivalent.

**Resolves it.** WP41, the accuracy fixes (§8.2.9 I1, I2).
