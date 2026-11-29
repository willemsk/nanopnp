---
id: REV-71
title: Stage 10's cache key does not move when the solver's algorithm does
area: verification
severity: medium
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-71 — Stage 10's cache key does not move when the solver's algorithm does

*Area:* verification. *Severity:* medium. *Found:* PR #89 (WP41), the `/wp-ship` review at `d704e84`.

**Measured.** Stage 10's key is the resolved case's solve provenance, the mesh digest and the
materials and field artefacts' hashes (`SolveStage.key`). WP41 changes NUM-16's stopping test and a
supplied field's source rule, and both move converged numbers (D3, D5), but neither enters the
key: the `newton` record lists no `field_floor_ratio` and no criterion, `ResolvedFields.parameters()`
carries no rule order, and `SOLVE_HASHES` does not move. A store written before WP41 therefore
serves its old solution as a hit after the upgrade, and the manifest cannot tell it from a WP41
one (FR-25, §5.3.2). The property is not WP41's alone: any change that moves a number without
moving a case key has it.

**Fixed.** The author ruled stage 10's key gains an algorithm revision (WP42, "Add to key + revision const"). `SOLVE_ALGORITHM_REVISION` (`io/resolved.py`) enters the solve provenance and the manifest and is bumped by any change that moves a converged number; the `newton` record gains `field_floor_ratio`; a supplied charge field's artefact parameters gain `quadrature_order`. The five `SOLVE_HASHES` are re-pinned, and `test_model_interface.py` and `test_manifest.py` hold the three keys. Stored solves from before this commit miss, which is the point. SPECIFICATION §5.3.2 states the route.
