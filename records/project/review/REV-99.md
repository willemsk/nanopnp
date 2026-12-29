---
id: REV-99
title: A put killed before the rename leaves a hidden staging directory nothing reclaims
area: coupling
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-99 — A put killed before the rename leaves a hidden staging directory nothing reclaims

*Area:* coupling. *Severity:* low. *Found:* WP46 review (finding 12).

A `put` killed between `staging.mkdir` and the rename (a SLURM time limit, SIGKILL) leaves a hidden `.<digest>.<pid>.<token>` directory with a full copy of the payload, in `artefacts/<slug>/<fanout>/`. Nothing enumerates or removes it.

**Fixed** in WP46: `put` removes hidden staging directories older than a day from the fan-out directory it writes into.
