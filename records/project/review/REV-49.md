---
id: REV-49
title: AXISYMMETRIC is replaced repeatedly
area: process
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-49 — AXISYMMETRIC is replaced repeatedly

*Area:* process. *Severity:* low. *Found:* PR #72 (WP34), a review finding not acted on.

**Measured.** The same `replace(AXISYMMETRIC, …)` is repeated at several call sites.

**Resolved.** WP46 D6: `Measures.at_order(order)` replaces the six `replace(AXISYMMETRIC, element_order=…)` call sites.
