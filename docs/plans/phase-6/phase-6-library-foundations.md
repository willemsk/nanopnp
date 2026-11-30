# Phase 6 (Cleanup and the kernel): a physics model composed of registered terms, on records a session can read

**Status: in progress. Delivered: WP6.01 to WP6.17. Amended 27 November 2026 (§8.2.62) by Fable 5.2 at high effort: the author ruled the kernel's design; WP6.13 to WP6.16 and the close by scope. Amended 29 November 2026 at WP6.14's implementation (§8.2.64 BN1) by Opus 5.5 at high effort, and at WP6.15's and WP6.16's plans (§8.2.65 BO1; §8.2.66 BP1) by Fable 5.2 at high effort: NUM-22's iterative solver first, both its blocks, and VER-17's pore in 3D coarse on every push and planned each night. Amended 30 November 2026 (RUL-P6.19-1 to RUL-P6.19-4) by Opus 5.5 at xhigh effort: the flow in 3D is WP6.18, held to a closed form and to its 2D twin; the corrections in 3D are not built; the phase's three process items are settled. Release: v0.7 (`v0.7.0`).**

## In brief

**What changes.** Seventeen packages are delivered: the model's equations rebuilt from small registered pieces, two
checks solved on a full 3D mesh with the solver they need, and outside packages that add physics without editing the
program. You ruled the fluid flow solved in 3D too, as one more package before the close. It checks the flow two ways:
the textbook flow in a straight charged tube, and a charged pore solved in 3D against the same pore in 2D, which a
trial matched to a third of a percent in the current and three quarters of one in the flow rate. The corrections that
depend on the distance to the wall stay untested in 3D, as you ruled. Two record fixes and one sentence settle the
phase's loose process items; users still see no 3D.

**Cost.** The new package: about 1 session carried, 3 to 5 agent hours and 5 to 7 times you act. Then the close: about
3 sessions, 2 to 3 hours and 4 touches. Every push's checks grow by about 80 seconds of one of four workers, plus the
tube's, not yet measured.

**What could go wrong.** The tube may need a fine 3D mesh to reach the textbook flow's 0.1 %. That limit stands, and a
miss the machine cannot reach comes to you. Until you switch on one repository setting, a pull request behind the main
line can still be merged.

**Your call.** Do you approve this amendment, by merging its pull request? Then switch on that setting and delete the
kernel's prototype branch. *Recommendation:* approve; it records your four rulings and departs from none.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are §8.2.49 to §8.2.67 (AY to BQ), WP6.17's
RUL-6.17-1 to RUL-6.17-4 and this amendment's RUL-P6.19-1 to RUL-P6.19-4. The text each amendment replaced is in [the
record](phase-6-record.md). This file keeps its first name: the library's foundations are Phase 7 (BC7), in [the input
note](../sessions/phases-6-to-11.md).

Phase 6 answers one question: **can the physics be rebuilt from registered terms, in the most modular structure,
before the library's foundations and the workbench are built on it?** Its gate is §8.1's.
§5.4.4 states [the kernel's design](../../design/kernel.md) as ruled.

True of the codebase today:

- **A model is a registered list of terms.** `physics/kernel.py` holds the records: terms add contributions to
  slots, and each slot is integrated once. `physics/registry.py` registers the six models, and no term names the
  backend (VER-65). A switch is a record in `io/switches.py`, the log branch's among them (`numerics.log_variables`).
- **3D runs in the benchmarks alone.** `numerics/measures.py` `PLANAR_3D` integrates on tetrahedra, each measure
  refuses a mesh of another dimension, and `mesh/adapter.py` `from_ngsolve` refuses a 3D mesh.
  `mesh/primitives.py` `mesh_cylinder_pore_3d` meshes the pore's fluid. `numerics/iterative.py` `SplitGmres` is
  NUM-22's solver, which no case file can choose. NUM-17's gates sample tetrahedra and `Measures.azimuthal_factor` restores NUM-27's
  factor, so `CoupledModel.solve` and `qoi.extract` run on the pore's 3D mesh (VER-84). WP6.16's trial solved
  `pnp-ns` there with no change to the code (`prototype/wp6.16-flow-3d`). VER-14's test builds its Stokes context
  by hand, under the axisymmetric measure alone; `post/forces.py` writes `ngs.Id(2)`.
- **An installed package registers through `nanopnp.Registrar`**, found once a process by the entry-point group
  `nanopnp.extensions`.
- **Thirteen walks are stored** (VER-62's seven, VER-80's six). None takes PHY-23's switch with a stabilised mode,
  and none holds a cell Péclet number.

Risks: none is retired; WP6.14's measure of the direct solve in 3D and WP6.15's of the iterative one are data for
RSK-17.

Excluded: the library's foundations, Phase 7 (BC7); the workbench's rebuild and the composer's tool, Phase 8 (BC6);
a case file in 3D (N4); the corrections solved in 3D (RUL-P6.19-2) and the forces, Phase 11; a comparison with
the published results (BC8).

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| Order | The kernel, the 3D benchmarks, the installed packages, the flow in 3D, the close | 3D exercises the interface before it is public (BD1; BL9); the flow was ruled after its price (RUL-P6.19-1) |
| The kernel | Five registered pieces, the more modular structure before a held number, in three packages | The fourth package held no code (BL1, BL3) |
| A moved number | Re-pinned in its package once explained, in WP6.10 to WP6.12 alone | Undoing the one change tells a cleaner integral from a lost term (BL2) |
| The backend | No term names it | The more general line, and 3D tests its geometry (BL6) |
| 3D | Two benchmarks, NUM-22's iterative solver before the pore's; then the flow, held to a closed form and to its 2D twin; not the corrections | CON-01 becomes a test that can fail (BL4); the direct solve missed its marks (BN1); RUL-P6.19-1 to RUL-P6.19-3 |
| The carry | By the orchestrator, with no touches target | Each package reports its count (BC10; BL10) |

## Conventions established by earlier phases

- **A VER-62 miss is reverted, or re-pinned by ruling** (G10), which for the kernel's packages is taken in advance
  (BL2); **a moved edge edits `modularity-layering.yaml`** (VER-61).
- **A deviation from the validated model is a switch, default off** (`.claude/rules/physics-numerics.md`).
- **The schema and `nanopnp.PUBLIC` may change until v1.0**, each break in `CHANGELOG.md` (F4).
- **A cost is fixed after it is measured** (M2). **An open item is a `REV-nn` row** (H12).

## Work packages

WP6.10 to WP6.18 take `v0.7.0-alpha.10` to `v0.7.0-alpha.18`, in merge order; the close takes `v0.7.0` alone (§8.4.1;
BD1; §8.2.67 BQ11). A package's plan claims its proposed clauses, numbered on from VER-85.

### WP6.01 to WP6.17 — delivered

The record holds the longer rows.

| Package, merged | Live |
|---|---|
| [WP6.01](wp6.01-the-windows-leg.md), the Windows leg, 22 November | AZ8's ship rule |
| [WP6.02](wp6.02-the-cleanup-measure-audit-records.md), the cleanup's measure and records, 22 November | The reading limit binds a session's first window (AZ15) |
| [WP6.03](wp6.03-the-cleanup-instructions-copilot-host.md), the instructions, 23 November | The limit is 8,000 words |
| [WP6.04](wp6.04-the-ground-up-review.md), the ground-up review, 24 November | Its proposals ruled or carried (§8.2.53) |
| [WP6.05](wp6.05-the-orchestrator.md), the orchestrator, 24 November | `/np-carry wp <n>`; the limit binds every helper that implements (BD3) |
| [WP6.06](wp6.06-the-channel-axis-at-a-ragged-rim.md), the channel's axis at a ragged rim, 25 November | A change that moves the axis bumps `channel_axis_revision` (BE2) |
| [WP6.07](wp6.07-the-lean-carry.md), the lean carry, 26 November | A helper commits and the main session lands (BF11) |
| [WP6.08](wp6.08-the-guard-numbers.md), the guard numbers, 26 November | Six guard walks at 10⁻⁸, nightly, in the reference environment (VER-80) |
| [WP6.09](wp6.09-the-kernels-design.md), the kernel's design, 26 November | `prototype/wp6.09-kernel` at `1b5f5e3`, kept until WP6.12 merged (BJ3) |
| [WP6.10](wp6.10-the-composition.md), the composition, 27 November | No term names the backend (VER-65; VER-81) |
| [WP6.11](wp6.11-switches-as-data-and-the-forces.md), switches as data and the forces, 28 November | Readers take `io/switches.py`'s records; `numerics.log_variables` is a deviation the ladder refuses (BM2; VER-82) |
| [WP6.12](wp6.12-a-model-as-a-list-of-terms.md), a model as a list of terms, 28 November | A model's declared terms are derived (VER-56); `physics/models.py` became five modules |
| [WP6.13](wp6.13-ver-13-on-a-3d-mesh.md), VER-13 on a 3D mesh, 28 November | VER-83 on every push |
| [WP6.14](wp6.14-the-pores-3d-mesh.md), the pore's 3D mesh, 29 November | 212,466 unknowns at `R/12`; the direct step missed its marks (BN1) |
| [WP6.15](wp6.15-the-iterative-solver.md), NUM-22's iterative solver, 29 November | `SplitGmres`; no case file offers it |
| [WP6.16](wp6.16-ver-17-on-a-3d-mesh.md), VER-17 on a 3D mesh, the flow priced, 29 November | VER-84; `prototype/wp6.16-flow-3d` at `a63c036` stays until WP6.18 merges (BJ3) |
| [WP6.17](wp6.17-the-installed-packages.md), the installed packages, 30 November | A package registers through `nanopnp.Registrar` alone, interface version 1; a failed one stops every command, exit 3 (VER-85) |

### WP6.18 — the flow in 3D (CON-01; NUM-17; NUM-26; NUM-27; RUL-P6.19-1, RUL-P6.19-3)

Solves the flow on a 3D mesh in kept Tier 2 tests under `PLANAR_3D`; no case file, screen or public name changes
(N4). Two benchmarks, whose clauses its plan claims in §7.3, with Appendix A's CON-01 row:

- **The tube**: VER-14's Rice and Whitehead capillary on a 3D cylinder, the linear double layer and the Stokes flow
  built by hand as `tests/tier2/test_electroosmosis.py` builds them in 2D, not through `CoupledModel.solve`: a linear
  solve, with no Newton step for NUM-17's gates. Its velocity profile holds VER-14's 10⁻³ of the closed form in both of
  VER-14's regimes; a regime the machine cannot reach goes to the author (*What the author supplies*). The tube's
  length, mesh, solver and end conditions are its plan's.
- **The twin**: WP6.16's small charged pore, the five fields of `pnp-ns` at 1 M and 25 mV by `CoupledModel.solve`
  under `SplitGmres`, NUM-17's gates on, and `qoi.extract`, its current and flow rate against the axisymmetric twin
  solved in the same test, NUM-26's two routes agreeing, within a tolerance its plan argues before its first run from
  the 3D mesh's own refinement. The 3D mesh holds the fluid alone, so the twin's membrane takes a permittivity of
  10⁻⁶, as the trial's did; at 2 the twin's flow rate moves by 0.7 %. WP6.16's trial: 0.30 % and 0.75 % at `maxh`
  1.25 and wall 0.5, 71 s and 1.2 GiB, and 8 s in 2D at `maxh` 0.3 and wall 0.125.

Which mesh runs on every push is its plan's, within §7.6 and the 600 s bound; the trial's finer pore is four times
VER-84's coarse case. It starts from `prototype/wp6.16-flow-3d`'s script, which stays until it merges (BJ3).
About 1 session carried, 3 to 5 agent hours and 5 to 7 touches.

### The close

The end-of-phase report, the three platforms' full run and `v0.7.0`; `/np-ship phase 6` ships it. About 3 sessions,
2 to 3 agent hours and 4 touches.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 to 22, 24, 25 | The cleanup, the review, the guard numbers, the kernel, the 3D benchmarks, NUM-22's route, the registrar | **Settled**, 22 to 30 November 2026, by the author or by a package's plan before any run; the record holds the rows. 6 and 7 moved to Phase 7 (BC7) |
| 23 | Whether the flow in 3D is built, on WP6.16's price | **Settled by the author, 30 November 2026**: built, as WP6.18 (RUL-P6.19-1); the corrections in 3D not built (RUL-P6.19-2) |
| 26 | The flow's references in 3D | **Settled by the author, 30 November 2026** (RUL-P6.19-3): VER-14's profile on a 3D tube at its 10⁻³, and the small charged pore against its 2D twin |
| 27 | The twin's tolerance, argued from the 3D mesh's refinement; the tube's mesh and solver; which mesh runs on every push | **Settled, 30 November 2026**, before any run of the benchmarks. By [WP6.18's plan](wp6.18-the-flow-in-3d.md) (its D1, D2, D6): the tube 0.5 nm long, solved direct; the twin within 1 % in each current and 2 % in the flow rate with 0.5 nm on the wall, and half of each with 0.25 nm. By the author (RUL-6.18-1): the coarse mesh on every push, the fine one under `slow` |
| 28 | The process items left open in Phase 6: REV-294, REV-295, REV-299 | **Settled by the author, 30 November 2026** (RUL-P6.19-4): REV-294 and REV-299 fixed in this amendment; REV-295 the author's setting |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Merges; tags a session cannot push | Each package | The session dispatches `tag.yml` and prints the commands |
| The rulings on the 3D solve's measures, the solver's scope, the 3D pore's size and the flow in 3D | WP6.15 to WP6.18 | **Ruled**, 29 and 30 November 2026 (§8.2.64 BN1; §8.2.65 BO1; §8.2.66 BP1; RUL-P6.19-1); the record holds the rows |
| A ruling, if WP6.18's tube misses VER-14's 10⁻³ in a regime on the finest mesh the machine reaches | WP6.18 | The tube stops at its mesh, its miss carried to the close; the twin still gates |
| "Require branches to be up to date before merging" on `main`'s ruleset (§8.2.67 BQ7; REV-295) | Before the close | A pull request behind `main` can still be merged; REV-295 stays open |
| The prototypes' branches deleted: `prototype/wp6.09-kernel` now, `prototype/wp6.16-flow-3d` after WP6.18 merges (BJ3) | After the merges | They stay on `origin` |

## Verification

```bash
.claude/hooks/gate.sh run
uv sync --all-extras --group docs && uv run docs/scripts/generate.py && uv run mkdocs build --strict
```

| Package | Tier | Identifiers |
|---|---|---|
| WP6.05, WP6.09 | none kept | Outside N1's scope, or the prototype's runs (BJ1) |
| WP6.06 | 1 | VER-48 |
| WP6.08 | 2 | VER-80 |
| WP6.10 | 1, 2 | VER-81; VER-65; VER-14 to VER-18, VER-42, VER-77; the thirteen walks |
| WP6.11 | 1, 2 | VER-82; VER-22; VER-80's dielectric and log guards |
| WP6.12 | 1, 2 | VER-56; QR-14; VER-12, VER-13, VER-31; criterion 3's full check |
| WP6.13 | 1, 2 | VER-83; CON-01's two tests in `tests/tier1/test_measures.py` |
| WP6.14 | 1 | VER-10, restated for a 3D mesh |
| WP6.15 | 1, 2 | NUM-22 in `tests/tier1/test_iterative_solver.py` and `tests/tier2/test_iterative_solve_2d.py` |
| WP6.16 | 1, 2 | VER-84 in `tests/tier2/test_three_d_benchmarks.py`; the gates, the indicator and the factor on a 3D mesh in Tier 1 |
| WP6.17 | 1, 2 | VER-85 in `tests/tier2/test_installed_package.py`; `tests/tier1/test_extensions.py` |
| WP6.18 | 2 | VER-86 and VER-87 in `tests/tier2/test_three_d_flow.py` |

**The phase is complete when** (§8.1's gate):

1. **Tiers 1 and 2 pass on Linux, macOS and Windows**, on the close's own full run. No waiver (AY4); a miss is fixed.
2. **VER-62 is unmoved at 10⁻⁸** by every package but the kernel's: on a push its two walks, on the nightly run the
   other five (BA14). A miss is reverted, or re-pinned only by ruling (G10).
3. **The kernel's packages hold the seven walks and the guard numbers within 10⁻⁸, and VER-12 to VER-22, VER-31,
   VER-42 and VER-77 pass unchanged** (BC4; BL2). Met by WP6.10 and WP6.12: at most 2.898 × 10⁻¹², none re-pinned.
4. **A fresh package session starts under the reading limit** of 8,000 words (AZ18; BD3). A miss continues the
   cleanup.
5. **The author rules the kernel's design before its packages are planned** (BC2). Met by §8.2.62.
6. **The kernel's own Tier 1 tests pass** (FR-40; §5.4.4), **and a term an installed package registers is found by
   the command line and the workbench and named in the manifest, with its test** (BC5). Met by WP6.17 (VER-85).
7. **VER-61 and VER-65 hold**, VER-65 with the rule that no module holding a term imports the backend (BL6). A
   cycle or a new backend subpackage goes to the author (H6).
8. **Each row the phase owns is `fixed` or ruled** (AM4): REV-279, REV-67, REV-298, REV-300, REV-301, MOD-10; REV-294
   and REV-299, fixed, and REV-295, the author's setting (RUL-P6.19-4).
9. **Each proposal of the ground-up review is ruled or carried with its owner** (BA13). Met by §8.2.53.
10. **The wall with a ragged rim recovers its axis to VER-48's 10⁻⁶ rad.** Met on Linux by WP6.06; the close
    repeats it on the three platforms.
11. **Each carried package is reported with its sessions, agent hours and touches** (BC10; BL10).
12. **The guard numbers are stored** (BC3; VER-80). Met by WP6.08.
13. **VER-13 on a 3D mesh converges at its order** (CON-01; BL4), above a floor argued before any run. Met by
    WP6.13: orders 2.86 and 3.04 against 2.5 (VER-83).
14. **VER-17 on a 3D mesh holds VER-17's 2 %** (BL4) within WP6.14's marks, 4 GiB and 10 s a step, on `R/6` on
    every push and `R/12` under `slow` (BP1). Met by WP6.16 with WP6.15's solver: 0.194 % on both (VER-84); the
    direct solve missed the marks (BN1).
15. **The flow in 3D is priced** by WP6.16's trial, and the author rules on it. Met: built, the corrections not
    (RUL-P6.19-1, RUL-P6.19-2).
16. **NUM-22's iterative solver is built and measured on the pore's planned 3D mesh** (BN1), against WP6.14's marks
    and the direct solve. Met by WP6.15: 0.64 GiB and 9.02 s at `R/12`, within 2.7 × 10⁻¹⁰ of the direct step
    against 10⁻⁸.
17. **The flow on a 3D mesh holds both references** (CON-01's NOTE; RUL-P6.19-3): VER-14's profile on a 3D tube within
    VER-14's 10⁻³ of the closed form in both its regimes; and the small charged pore's current and flow rate within a
    tolerance of its axisymmetric twin that WP6.18's plan argues before its first run from the 3D mesh's own
    refinement, NUM-26's two routes agreeing in 3D. Prediction: the twin 0.30 % and 0.75 % (WP6.16's trial); the tube
    unmeasured in 3D, within 10⁻³ in 2D at `maxh` 0.2. A miss is investigated on a finer mesh and the tolerance
    stands; a miss the machine cannot reach goes to the author.

## End-of-phase report

The close fills it. It reports, each with the command or test that logs it:

- the three platforms' Tier 1 and Tier 2 counts and times, from the close's full run;
- VER-62's largest relative drift per walk and platform, and the guard numbers' per switch, at WP6.12
  (stabilisation mode named); each walk a kernel package re-pinned, with its old and new values and the cause;
- the prototype's drift on each of the thirteen stored walks, and the design as ruled;
- the kernel's terms with the test each has, and each term an installed package registered in the close's run;
- the 3D benchmarks: each mesh with its element count and error, the observed order, the pore's conductance
  against the closed form, the direct and the iterative solve's peak memory and time, the price of the flow in 3D, and
  the flow's two references in 3D: the tube's profile error and the twin's differences, each mesh with its unknowns,
  seconds and peak;
- the reading baseline and a fresh session's reading against the limit (`usage.py`);
- the ground-up review's proposals by ruling: kept, changed now, changed later, dropped;
- the ragged-rim wall's axis over its perturbed draws, and 2WCD's channel axis against 0.0073 nm (WP6.06);
- the orchestrator's three facts, each package it carried with its sessions, agent hours and touches against the
  packages before it, and the count behind the browser tests' path rule;
- the word counts of the records the cleanup cut, before and after;
- the review register's counts by status, and `holds-now.yaml`'s `open:` lines;
- the push gate's and CI's times;
- the phase's measured cost in sessions, agent hours and touches against this plan's estimate.
