# Beyond v1: the workbench audit's platform vision, the input to the next project re-plan

**Status: input note, written 13 December 2026 at `/np-plan amend 8` (RUL-P8.4-1); read at the `/np-plan project` of
28 December 2026, which ruled where each item goes (RUL-p1144-1 to RUL-p1144-3, RUL-p1144-13). Every item is placed, in
*Where each item went* below, and the note is closed.**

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

## Where each item went

The re-plan postponed v1.0 and put the four post-v1 waves in front of it as Phases 13 to 16
([its rulings](../../../specification/history/pr1144-the-project-rescoped-to-v1-0.md)), so four of the five items are
now inside v1 rather than after it.

| Item | Where it went |
|---|---|
| Physics models tagged by modality | Phase 14 brings the first modality beside the continuum solve, the analyte's trajectories of FR-54, and Phase 16 the simulation packages. N3 is lifted for a sensing trajectory alone and N2 outside the core library; a transient field solution stays excluded (RUL-p1144-1) |
| Study as a typed workflow graph across scales | Phase 14, above `Case` and the stages as the note proposed, with the trajectory datasets below (RUL-p1144-1) |
| Trajectory datasets in the results file | Phase 14, with FR-54: the dwell times, the trends and any reconstructed current trace, each reported with its band (RUL-p1144-1) |
| Inverse design and calibration | Phase 15, as FR-55: one objective grammar over the exposed values, a project's experimental datasets and its definitions, with FR-47's sensitivity map as its first gradient and Spike 1's adjoint behind its second level (RUL-p1144-1) |
| A trial of Dockview in Lumino's place | Not taken. RSK-20 stays open with FlexLayout measured as its alternative, Lumino pinned and shipped in the wheel, and the risk read again at the next project round (RUL-p1144-13) |
