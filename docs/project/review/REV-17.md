---
id: REV-17
title: A warm start is gated on free prose in the stabilisation provenance
area: numerics
severity: low
status: fixed
ruling: '[WP41](../../plans/phase-4/wp41-accuracy-fixes.md)'
---

# REV-17 — A warm start is gated on free prose in the stabilisation provenance

*Area:* numerics. *Severity:* low. *Found:* PR #28 (WP12), a VER-37 semantics question for the
author.

**Measured.** `solve/state.py` compares the whole `model.stabilisation_provenance` subtree,
including its `note` prose (`physics/stabilisation.py`), so a reworded note refuses a valid warm
start. It fails closed.

**Resolves it.** WP41, the accuracy fixes (§8.2.9 I1, I2).
