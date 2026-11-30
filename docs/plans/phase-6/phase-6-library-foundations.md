# Phase 6 (Cleanup and the kernel): a physics model composed of registered terms, on records a session can read

**Status: in progress. Delivered: WP6.01 to WP6.17. Amended 27 November 2026 (§8.2.62) by Fable 5.2 at high effort: the author ruled the kernel's design; WP6.13 to WP6.16 and the close by scope. Amended 29 November 2026 at WP6.14's implementation (§8.2.64 BN1) by Opus 5.5 at high effort, and at WP6.15's and WP6.16's plans (§8.2.65 BO1; §8.2.66 BP1) by Fable 5.2 at high effort: NUM-22's iterative solver first, both its blocks, and VER-17's pore in 3D coarse on every push and planned each night. Amended 30 November 2026 (RUL-P6.19-1 to RUL-P6.19-4) by Opus 5.5 at xhigh effort: the flow in 3D is WP6.18, held to a closed form and to its 2D twin; the corrections in 3D are not built; the phase's three process items are settled. Release: v0.7 (`v0.7.0`).**

## In brief

**What changes.** Seventeen packages are delivered: the model's equations rebuilt from small registered pieces,
two checks solved on a full 3D mesh with the solver they need, and outside packages that add physics without
editing the program. You have ruled that the fluid flow is solved in 3D too, as one more package before the
close. It checks the flow two ways: the textbook flow in a straight charged tube, solved in 3D, and a charged pore
solved in 3D against the same pore in 2D, which a trial matched to a third of a percent in the current and three
quarters in the flow rate. The corrections that depend on the distance to the wall stay untested in 3D, as you
ruled. Two record fixes and one sentence settle the phase's loose process items; users still see no 3D.

**Cost.** The new package: about 1 session carried, 3 to 5 agent hours and 5 to 7 times you act, as the last
two did. Then the close: about 3 sessions, 2 to 3 hours and 4 touches. Every push's
checks grow by about 80 seconds of one of four workers, plus the tube's, not yet measured.

**What could go wrong.** The tube may need a fine 3D mesh to reach the 2D check's 0.1 %. That limit stands, and a
miss the machine cannot reach comes to you. Until you switch on one repository setting, a pull request behind the
main line can still be merged.

**Your call.** Do you approve this amendment, by merging its pull request? Then switch on that setting.
*Recommendation:* approve; it records your four rulings and departs from none.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are §8.2.49 to §8.2.66 (AY to BP), WP6.17's RUL-6.17-1 to
RUL-6.17-4 and this amendment's RUL-P6.19-1 to RUL-P6.19-4. The
text each amendment replaced is in [the record](phase-6-record.md). This file keeps its first name: the library's
foundations are Phase 7 (BC7), in [the input note](../sessions/phases-6-to-11.md).

Phase 6 answers one question: **can the physics be rebuilt from registered terms, in the most modular structure,
before the library's foundations and the workbench are built on it?** Its gate is §8.1's.
§5.4.4 states [the kernel's design](../../design/kernel.md) as ruled.

True of the codebase today:

- **A model is assembled in one class.** `physics/models.py` `CoupledModel.residual_form` assembles the weak forms,
  and `physics/terms.py` holds a `Term` for each, for display alone (GU-01).
- **A switch is code, and the log branch has no case key.** `physics/models.py` `SWITCHES` is a closed tuple that
  `io/defaults.py` `SWITCH_PATHS` repeats; only `models.create(..., log_variables=True)` reaches NUM-02's branch
  (REV-298).
- **A drift and a force are written three times.** The ionic force is in `physics/flow.py`
  `electrical_body_force`, `CoupledModel._flow_state` and `post/forces.py` `_integrands`;
  `physics/stabilisation.py` `advective_velocity` writes the drifts again and leaves out PHY-23's decrement
  (REV-300).
- **Two dimensions are written into the forms.** `ngs.Id(2)` in `stabilisation.py` and `post/forces.py`;
  `mesh/adapter.py` `from_ngsolve` refuses a 3D mesh. Since WP6.13
  `numerics/measures.py` has a planar 3D measure with a stated rule on tetrahedra, and each measure refuses a mesh
  of another dimension. Since WP6.14 `mesh/primitives.py` `mesh_cylinder_pore_3d` meshes the pore's fluid in 3D,
  gated on its tetrahedra; one step of the direct solve on it takes 6.00 GiB and 51.5 s. Since WP6.15
  `numerics/iterative.py` `SplitGmres`, NUM-22's split-preconditioned GMRES, takes the step in 0.64 GiB and 9.0 s;
  a solve takes it as `solver=SplitGmres`, and no case file can choose it. Since WP6.16 NUM-17's gates sample a
  tetrahedral mesh, the indicator steps along the mesh's last coordinate and `Measures.azimuthal_factor` restores
  NUM-27's factor, so `CoupledModel.solve` and `qoi.extract` run on the pore's 3D mesh (VER-84). WP6.16's trial solved `pnp-ns` there
  with no change to the code (`prototype/wp6.16-flow-3d`); VER-14's test builds its Stokes context by hand, under the
  axisymmetric measure alone.
- **An installed package registers through `nanopnp.Registrar`** since WP6.17, found once a process by the
  entry-point group `nanopnp.extensions`; `PUBLIC` holds no registering function (REV-67, fixed).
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

| Package | Live |
|---|---|
| [WP6.01](wp6.01-the-windows-leg.md), the Windows leg (REV-277; AY4), 22 November 2026 | AZ8's ship rule |
| [WP6.02](wp6.02-the-cleanup-measure-audit-records.md), the cleanup's measure and records (AZ9 to AZ17), 22 November 2026 | The reading limit binds a session's first window (AZ15) |
| [WP6.03](wp6.03-the-cleanup-instructions-copilot-host.md), the instructions (AZ18 to AZ21), 23 November 2026 | The limit is 8,000 words |
| [WP6.04](wp6.04-the-ground-up-review.md), the ground-up review (BA10 to BA13), 24 November 2026 | Its proposals are ruled or carried (§8.2.53) |
| [WP6.05](wp6.05-the-orchestrator.md), the orchestrator (BC10, BC15; BD2 to BD6), 24 November 2026 | `/np-carry wp <n>` carries a package; the limit binds every helper that implements (BD3) |
| [WP6.06](wp6.06-the-channel-axis-at-a-ragged-rim.md), the channel's axis at a ragged rim (REV-279; VER-48; BA8; BB1), 25 November 2026 | The axis may differ by about 1° from v0.6's; a change that moves it bumps `channel_axis_revision` (BE2) |
| [WP6.07](wp6.07-the-lean-carry.md), the lean carry (BF1 to BF11), 26 November 2026 | A helper commits and the main session lands (BF11) |
| [WP6.08](wp6.08-the-guard-numbers.md), the guard numbers (BC3; BI1, BI2; VER-80), 26 November 2026 | Six guard walks held at 10⁻⁸, nightly, in the reference environment alone |
| [WP6.09](wp6.09-the-kernels-design.md), the kernel's design (BC2, BC5; BJ1 to BJ3), 26 November 2026 | The prototype's branch, `prototype/wp6.09-kernel` at `1b5f5e3`, stays until WP6.12 merges (BJ3) |
| [WP6.10](wp6.10-the-composition.md), the composition (FR-40; §5.4.4; BL1, BL5, BL6; REV-300; VER-81), 27 November 2026 | No term names the backend, its module on `term_modules:` (VER-65); `CoupledModel.terms_in_force()` decides from the switch records since WP6.11; PHY-23 under a stabilised mode assembled fifty times slower until WP6.11's ship compiled each slot (REV-302, fixed) |
| [WP6.11](wp6.11-switches-as-data-and-the-forces.md), switches as data and the forces (FR-40; FR-25; NUM-02; BL7; BM1 to BM3; REV-298; VER-82), 28 November 2026 | Readers take `io/switches.py`'s records; `numerics.log_variables` is a deviation the ladder refuses (BM2) |
| [WP6.12](wp6.12-a-model-as-a-list-of-terms.md), a model as a list of terms, and the full check (FR-20; QR-13; QR-14; VER-56, VER-65; BC1, BC4; BL1 to BL3, BL6; MOD-10), 28 November 2026 | A model is a registered list of terms, its declared terms derived (VER-56); `CoupledModel` builds the three coupled lists; `physics/models.py` is five modules, no re-export; every model's terms name no backend (VER-65) |
| [WP6.13](wp6.13-ver-13-on-a-3d-mesh.md), VER-13 on a 3D mesh (CON-01; BL4; VER-83), 28 November 2026 | VER-83 on every push, at orders 2.86 and 3.04 against a floor of 2.5; a measure refuses a mesh of another dimension |
| [WP6.14](wp6.14-the-pores-3d-mesh.md), the pore's 3D mesh, its solve measured first (CON-01; VER-10; BL4; BN1; REV-301), 29 November 2026 | `mesh_cylinder_pore_3d` gates its tetrahedra at the triangle's floor, `optsteps3d` 8: 212,466 unknowns at `R/12`. One direct step there takes 6.00 GiB and 51.5 s against marks of 4 GiB and 10 s, so NUM-22's solver comes first (BN1) |
| [WP6.15](wp6.15-the-iterative-solver.md), NUM-22's iterative solver, measured on the pore's 3D mesh (NUM-22; CON-07; BN1; BO1), 29 November 2026 | `SplitGmres` takes one step at `R/12` in 0.64 GiB and 9.02 s, 21 iterations, within 2.7 × 10⁻¹⁰ of the direct step; the flow's block is checked in 2D alone; no case file or screen offers it (D5) |
| [WP6.16](wp6.16-ver-17-on-a-3d-mesh.md), VER-17 on a 3D mesh, and the flow in 3D priced (CON-01; NUM-17; NUM-24; NUM-27; BL4; BP1; VER-84), 29 November 2026 | VER-84 on every push at `R/6` and under `slow` at `R/12`, each 0.194 % from the closed form; the flow in 3D runs with no change to the code, priced for decision 23; the prototype's branch, `prototype/wp6.16-flow-3d` at `a63c036`, stays until the author rules (BJ3) |
| [WP6.17](wp6.17-the-installed-packages.md), the installed packages (FR-25; FR-40; FR-45; QR-14; BC5; BL8; REV-67; VER-85), 30 November 2026 | An installed package registers through `nanopnp.Registrar` alone, declaring interface version 1; a failed one stops every command, exit 3; a selected registration's digest keys the solve; each term in force is listed with its case, three shipped ones `unverified` (REV-6.17-2); a break of the interface raises `Registrar.API_VERSION` |

### WP6.18 — the flow in 3D (CON-01; NUM-17; NUM-26; NUM-27; RUL-P6.19-1, RUL-P6.19-3)

Solves the flow on a 3D mesh in kept Tier 2 tests, under `PLANAR_3D` and `SplitGmres`, NUM-17's gates on, through the
production functions; no case file, screen or public name changes (N4). Two benchmarks, whose clauses its plan claims in
§7.3, with Appendix A's CON-01 row:

- **The tube**: VER-14's Rice and Whitehead capillary on a 3D cylinder, the double layer and the Stokes flow built as
  `tests/tier2/test_electroosmosis.py` builds them in 2D, its velocity profile within VER-14's 10⁻³ of the closed form,
  in the thick double layer at least. The tube's length, mesh and end conditions are its plan's.
- **The twin**: WP6.16's small charged pore, `pnp-ns` at 1 M and 25 mV by `CoupledModel.solve` and `qoi.extract`, its
  current and flow rate against the axisymmetric twin solved in the same test, NUM-26's two routes agreeing, within a
  tolerance its plan argues before its first run from the 3D mesh's own refinement. WP6.16's trial: 0.30 % and 0.75 %
  at `maxh` 1.25 and wall 0.5, 71 s and 1.2 GiB, and 8 s in 2D.

Which mesh runs on every push is its plan's, within §7.6 and the 600 s bound; the trial's finer pore is four times
VER-84's coarse case. It starts from `prototype/wp6.16-flow-3d`'s script, which stays until it merges (BJ3). The
corrections and the forces in 3D stay out (RUL-P6.19-2). About 1 session carried, 3 to 5 agent hours and 5 to 7 touches.

### The close

The end-of-phase report, the three platforms' full run and `v0.7.0`; `/np-ship phase 6` ships it. About 3 sessions,
2 to 3 agent hours and 4 touches.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 to 14, 17, 18 | The cleanup, the review, the numbering, the guard numbers, the main session's model | **Settled**, 22 to 26 November 2026; the record holds the rows. 6 and 7 moved to Phase 7 (BC7) |
| 15, 16 | The touches target; the kernel's design, its packages, the 3D benchmark | **Settled by the author, 27 November 2026**: no target (BL10); BL1 to BL9 |
| 19 | The slots' cut, each slot's rule, and the names of the context's operators | **Settled**, WP6.10's plan (D2, D3) |
| 20 | The path of the log branch's case key; where the records live for `io/` (VER-61) | **Settled**, WP6.11's plan: `numerics.log_variables` (BM1); `io/switches.py` (D1) |
| 21 | The floor of VER-13's observed order on a 3D mesh, and its three sizes | **Settled**, WP6.13's plan, before any run: 2.5, against the meshes' own sizes; 0.4, 0.2 and 0.1 nm on a cylinder 1 nm long (D5, D6) |
| 22 | The marks of the 3D direct solve, on CI's runners: peak memory and time; the benchmark's marker | **Settled**, WP6.14's plan, before any run: a peak of at most 4 GiB and a step of at most 10 s (D5). **Missed**: 6.00 GiB and 51.5 s at `R/12`; **ruled by the author, 29 November 2026** (§8.2.64 BN1): NUM-22's iterative solver first, which **met them**, 0.64 GiB and 9.02 s. **The marker ruled by the author, 29 November 2026** (§8.2.66 BP1): `R/6` on every push, `R/12` under `slow` |
| 23 | Whether the flow in 3D is built, on WP6.16's price | **Settled by the author, 30 November 2026**: built, as WP6.18 (RUL-P6.19-1); the corrections in 3D not built (RUL-P6.19-2) |
| 24 | Whether a script may take the registrar | **Settled by the author, 30 November 2026**, at WP6.17's plan: an installed package alone registers, and the guide carries a package of two files to copy (RUL-6.17-1) |
| 25 | NUM-22's route within CON-07, and its tolerance against the direct solve | **Settled**, WP6.15's plan, before any run: NGSolve's own GMRES, block smoother and UMFPACK, both blocks (§8.2.65 BO1), NUM-22 amended in its commit; 10⁻⁸ per field (D1 to D4) |
| 26 | The flow's references in 3D | **Settled by the author, 30 November 2026** (RUL-P6.19-3): VER-14's profile on a 3D tube at its 10⁻³, and the small charged pore against its 2D twin |
| 27 | The twin's tolerance, argued from the 3D mesh's refinement; the tube's mesh and regimes; which mesh runs on every push | **WP6.18's plan**, before its first run (RUL-P6.19-3) |
| 28 | The process items left open in Phase 6: REV-294, REV-295, REV-299 | **Settled by the author, 30 November 2026** (RUL-P6.19-4): REV-294 and REV-299 fixed in this amendment; REV-295 the author's setting |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Merges; tags a session cannot push | Each package | The session dispatches `tag.yml` and prints the commands |
| A ruling, if WP6.14's measure misses its marks | WP6.15 | **Ruled 29 November 2026** (§8.2.64 BN1): "First build the iterative solver the specification already requires before any 3D capability (NUM-22). Then measure the planned mesh again." |
| How much of NUM-22's solver WP6.15 builds | WP6.15's plan | **Ruled 29 November 2026** (§8.2.65 BO1): "Both parts now" |
| A ruling, if WP6.15's measure misses the same marks | WP6.16 | **Not needed**: the measure met them, 29 November 2026 |
| How large the 3D pore's benchmark is on every push | WP6.16's plan | **Ruled 29 November 2026** (§8.2.66 BP1): "Coarse every push, planned nightly" |
| The ruling on the flow in 3D | After WP6.16 | **Ruled 30 November 2026** (RUL-P6.19-1): "Flow in 3D as a new WP in phase 6." |
| A ruling, if WP6.18's tube misses VER-14's 10⁻³ on the finest mesh the machine reaches | WP6.18 | The tube stops at its mesh, its miss carried to the close; the twin still gates |
| "Require branches to be up to date before merging" on `main`'s ruleset (§8.2.67 BQ7; REV-295) | Before the close | A pull request behind `main` can still be merged by the button; REV-295 stays open |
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
| WP6.10 | 1, 2 | VER-81; VER-65; VER-14 to VER-18, VER-42, VER-77; VER-62's and VER-80's thirteen walks |
| WP6.11 | 1, 2 | VER-82; VER-22; VER-80's dielectric and log guards |
| WP6.12 | 1, 2 | VER-56 and QR-14's one class restated; VER-12, VER-13, VER-31; criterion 3's full check |
| WP6.13 | 1, 2 | VER-83; CON-01's two tests in `tests/tier1/test_measures.py`; VER-07, VER-12, VER-13 unchanged |
| WP6.14 | 1 | VER-10, restated for a 3D mesh |
| WP6.15 | 1, 2 | NUM-22's two Tier 1 tests in `tests/tier1/test_iterative_solver.py` and three Tier 2, one run twice, in `tests/tier2/test_iterative_solve_2d.py`; VER-17 at `R` 50 under both solvers |
| WP6.16 | 1, 2 | VER-84 in `tests/tier2/test_three_d_benchmarks.py`, on `R/6` and, under `slow`, on `R/12`; five Tier 1 tests of the gates, the indicator and the restored factor on a 3D mesh, and CON-01's refusal test restated |
| WP6.17 | 1, 2 | VER-85 in `tests/tier2/test_installed_package.py`, its fixture distribution found by fresh processes; `tests/tier1/test_extensions.py` for each refusal, each registry's read, the record and the keys, and each term's case |
| WP6.18 | 2 | The tube's and the twin's clauses, numbered by its plan, with VER-84's file or one its plan names |

**The phase is complete when** (§8.1's gate):

1. **Tiers 1 and 2 pass on Linux, macOS and Windows**, on the close's own full run. No waiver (AY4); a miss is fixed.
2. **VER-62 is unmoved at 10⁻⁸** by every package but the kernel's: on a push its two walks, on the nightly run the
   other five (BA14). A miss is reverted, or re-pinned only by ruling (G10).
3. **WP6.12 holds all seven walks and the guard numbers (VER-80) within 10⁻⁸ of their pins before it merges, and
   VER-12 to VER-22, VER-31, VER-42 and VER-77 pass unchanged** (BC4). A walk that the kernel's structure moved is
   re-pinned in its package on VER-62's three conditions, the pull request listing old and new (BL2).
   Prediction: round-off alone where a slot is today's integral (the prototype: at most 2.9 × 10⁻¹²); a slot cut
   otherwise may move a walk by its quadrature error. A move that fails one of the three stops the package for the
   author; any other miss is fixed or reverted.
   Met by WP6.10 and WP6.12: the thirteen walks at most 2.898 × 10⁻¹² (`2wcd-charged`), none re-pinned; the
   benchmarks unchanged.
4. **A fresh package session starts under the reading limit** of 8,000 words (AZ18; BD3). A miss continues the
   cleanup.
5. **The author rules the kernel's design before its packages are planned** (BC2). Met by §8.2.62.
6. **The kernel's own Tier 1 tests pass** (FR-40; §5.4.4), **and a term an installed package registers is found by
   the command line and the workbench and named in the manifest, with its test** (BC5; WP6.17). Met by WP6.17:
   VER-85 at 0.155 %, the manifest naming the package, its version, digest and case.
7. **VER-61 and VER-65 hold**, VER-65 with the rule that no module holding a term imports the backend (BL6). A
   cycle or a new backend subpackage goes to the author (H6).
8. **Each row the phase owns is `fixed` or ruled** (AM4): REV-279, REV-67, REV-298, REV-300, REV-301, MOD-10; REV-294
   and REV-299, fixed, and REV-295, the author's setting (RUL-P6.19-4).
9. **Each proposal of the ground-up review is ruled or carried with its owner** (BA13). Met by §8.2.53.
10. **The wall with a ragged rim recovers its axis to VER-48's 10⁻⁶ rad.** Met on Linux by WP6.06; the close
    repeats it on the three platforms.
11. **Each carried package is reported with its sessions, agent hours and touches** (BC10; BL10).
12. **The guard numbers are stored** (BC3; VER-80). Met by WP6.08.
13. **VER-13 on a 3D mesh converges at its order** (CON-01; BL4): on three meshes, each half the size of the last,
    the error against the closed form falls at an observed order above a floor that WP6.13's plan argues before
    any run. Prediction: order 3, for elements of order 2 on a curved mesh; the trial measured 3.8 × 10⁻³ at size
    0.4. A miss is investigated, and the floor stands.
   Met by WP6.13: orders 2.86 and 3.04 against a floor of 2.5 (VER-83).
14. **VER-17 on a 3D mesh holds VER-17's 2 %**, with the potential and the ions (BL4), after a measure of its solve
    meets the marks WP6.14's plan registered: a peak of at most 4 GiB and a step of at most 10 s. A measure that
    misses goes to the author: a coarser mesh, another solver, or the benchmark stops at its mesh. A conductance
    outside 2 % is investigated, on a finer mesh where the measure allows; the tolerance stands. It is held on
    two meshes: `R/6` on every push, and the planned mesh under `slow` (§8.2.66 BP1).
   WP6.14's direct solve missed both at `R/12`, 6.00 GiB and 51.5 s (§8.2.64 BN1). Met by WP6.16 with WP6.15's
   solver: 0.194 % on `R/6` in 19 s and on `R/12` in 61 s (VER-84).
15. **The flow in 3D is priced** by WP6.16's trial, in §8.3's units with its numbers; the author rules on it.
   Met by WP6.16: `pnp-ns` solves in 3D with no change to the code, 117 s and 1.64 GiB at `R/6`. The author ruled
   it built and the corrections not (RUL-P6.19-1, RUL-P6.19-2).
16. **NUM-22's iterative solver is built and measured on the pore's planned 3D mesh** (BN1): one Newton step of
    VER-17's three fields at `R/12` against WP6.14's marks, which stand, and its answer against the direct solve's
    at a tolerance WP6.15's plan argues before any run. A miss goes to the author again.
   Met by WP6.15: 0.64 GiB and 9.02 s at `R/12`, each field within 2.7 × 10⁻¹⁰ of the direct step against 10⁻⁸;
   the direct step took 6.00 GiB and 47.3 s.
17. **The flow on a 3D mesh holds both references** (CON-01's NOTE; RUL-P6.19-3): VER-14's profile on a 3D tube within
    VER-14's 10⁻³ of the closed form; and the small charged pore's current and flow rate within a tolerance of its
    axisymmetric twin that WP6.18's plan argues before its first run from the 3D mesh's own refinement, NUM-26's two
    routes agreeing in 3D. Prediction: the twin 0.30 % and 0.75 % (WP6.16's trial); the tube unmeasured in 3D, within
    10⁻³ in 2D at `maxh` 0.2. A miss is investigated on a finer mesh and the tolerance stands; a miss the machine
    cannot reach goes to the author.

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
