# Beyond v1: the workbench audit's platform vision, the input to the next project re-plan

**Status: input note, written 13 December 2026 at `/np-plan amend 8` (RUL-P8.4-1); the `/np-plan project` that runs
after Phase 8's close (RUL-P8.4-13) reads it, rules where each item goes and records the ruling here.**

Planning, not requirements: `SPECIFICATION.md` governs. The author folded every finding of
[the workbench audit of 13 December 2026](../../design/reviews/2026-12-13-workbench-audit.md) inside v1's scope into
Phase 8 ([its ledger](../phase-8/audit-ledger.md)), with the plugin interface opened, undo and redo, and a Python
console and notebooks. The items below were not taken, because three of them collide with v1's exclusions (§3.5) and
the rest are new capabilities that no phase holds. Changing either is a project-level decision, not an amendment of a
phase (`.claude/skills/np-plan/amend.md`).

| Item | The audit's section | Why it is not in Phase 8 | What a re-plan decides |
|---|---|---|---|
| Physics models tagged by modality (continuum FEM, Brownian dynamics, molecular dynamics), each sharing the exposed values | §6.2 | N2 makes molecular dynamics an input that the product does not produce, and N3 excludes Brownian dynamics and simulated current traces | Whether v1's exclusions change, or the item waits for after v1.0 |
| Study as a typed workflow graph across scales (an ePNP-NS solve feeding a BD trajectory, MD production feeding an ensemble and fitted `D(r, z)` or `ε(r, z)` files) | §6.2 | N2, N3, and N6, which leaves fitting corrections from MD to a separate later tool | As above; the stage registry (`Registrar.stage`) already allows a later stage |
| Trajectory datasets in `results.yaml`: `I(t)`, dwell times, power spectra, a PMF `W(z)` | §6.2 | N3 excludes time-dependent results | As above |
| Inverse design and calibration: an optimiser bound to exposed values, aiming at an output, a definition or an experimental dataset's residual, every candidate a run with its manifest | §6.3 | A new library capability (an `optimise/` package and its registry) that no phase holds; FR-47's adjoint sensitivity (Phase 9) is its first gradient | Which phase holds it, after FR-47 and the experimental datasets of WP8.24 exist |
| A trial of Dockview in Lumino's place | §3.2, §6 | RSK-20 is open with an alternative measured on a miss (RUL-P8.2-12); Phase 8 cuts its patches of Lumino instead (RUL-P8.4-12) | Whether Lumino's maintenance warrants a trial, on RSK-20's evidence at Phase 8's close |

What Phase 8 leaves in place for these items: the plugin interface opened for suites, item kinds, queue jobs and
streams (WP8.23); experimental datasets and their residuals in the library (WP8.24); the console and notebooks,
which change a project only through `nanopnp.api` (WP8.25); and the sweep's samplers with their seeds (WP8.29).

## Ruled at the project re-plan of 28 December 2026

A second, independent round (pull request 1150; RUL-p1150-1) ruled on each item. Pull request 1144 holds another
answer, and the author merges one of the two.

| Item | Where it goes |
|---|---|
| Physics models tagged by modality | Not taken. Brownian dynamics enters as Phase 14's sensing trajectories alone, for which N3 is lifted (RUL-p1150-5); molecular dynamics stays behind N2 with the companion packages, after v1.0 (RUL-p1150-10) |
| Study as a workflow graph across scales | Phase 14, for a study that chains solves and trajectories; the scales of molecular simulation after v1.0 |
| Trajectory datasets in `results.yaml` | Phase 14, kept small |
| Inverse design and calibration | After v1.0, first in the backlog's order, unnumbered (RUL-p1150-10) |
| A trial of Dockview in Lumino's place | A standalone package, by the author's choice against the recommendation (RUL-p1150-22; RSK-20) |
