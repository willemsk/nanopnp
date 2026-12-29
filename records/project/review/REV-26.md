---
id: REV-26
title: stabilisation_parameters returns an empty mapping off the coupled model
area: interface
severity: low
status: fixed
ruling: '[WP41](../../plans/phase-4/wp41-accuracy-fixes.md)'
---

# REV-26 — stabilisation_parameters returns an empty mapping off the coupled model

*Area:* interface. *Severity:* low. *Found:* PR #28 (WP12).

**Measured.** `LadderResult.stabilisation_parameters` returns `{}` for a model that is not a
`CoupledModel`, rather than refusing or naming the mode.

**Resolves it.** WP41, the accuracy fixes (§8.2.9 I1, I2).
