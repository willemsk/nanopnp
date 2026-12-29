# Phase 6 (Cleanup and the kernel): a physics model composed of registered terms, on records a session can read

**Status: delivered. Delivered: WP6.01 to WP6.18, and the close on 30 November 2026, whose merge takes `v0.7.0`. Amended 27 November 2026 (§8.2.62) by Fable 5.2 at high effort: the author ruled the kernel's design; WP6.13 to WP6.16 and the close by scope. Amended 29 November 2026 at WP6.14's implementation (§8.2.64 BN1) by Opus 5.5 at high effort, and at WP6.15's and WP6.16's plans (§8.2.65 BO1; §8.2.66 BP1) by Fable 5.2 at high effort: NUM-22's iterative solver first, both its blocks, and VER-17's pore in 3D coarse on every push and planned each night. Amended 30 November 2026 (RUL-P6.19-1 to RUL-P6.19-4) by Opus 5.5 at xhigh effort: the flow in 3D is WP6.18, held to a closed form and to its 2D twin; the corrections in 3D are not built; the phase's three process items are settled. Release: v0.7 (`v0.7.0`).**

## In brief

**What changes.** Phase 6 closes as version 0.7.0; nothing in the program changes at the close. Over the phase,
eighteen packages rebuilt the model's equations from small registered pieces, solved four checks on full 3D meshes,
let an outside package add physics without editing the program, and cut the records a session reads. The close
measured the phase's numbers again on its own copy and ran the nightly tests on Linux, macOS and Windows: every stored
number holds, the 3D checks land where their packages left them, and no review item is open. The release notes list
each change that breaks an older script, with its remedy; a case file written for 0.6 runs unchanged.

**Cost.** The work estimated after the review took about 28 sessions, 35 agent hours and 100 times you acted, against
45 sessions, 36 to 67 hours and 75 touches with the close; the whole phase about 52 sessions, 49 hours and 166
touches. The close: one session so far, against about 3. A user pays nothing.

**What could go wrong.** A session that starts a package still reads more than the agreed limit at times: one of the
last package's two starts read about 9,300 words against 8,000. The plan says a miss continues the cleanup, and a
deferred review item carries it to the next phase's plan.

**Your call.** Whether the next close waits for its own run on the three systems: this one merged before its run had
ended, and the release's run passed on all three before 0.7.0 was published. *Recommendation:* it waits. The two
prototype branches are deleted.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are §8.2.49 to §8.2.67 (AY to BQ), WP6.17's
RUL-6.17-1 to RUL-6.17-4 and this amendment's RUL-P6.19-1 to RUL-P6.19-4. The text each amendment replaced is in [the
record](phase-6-record.md). This file keeps its first name: the library's foundations are Phase 7 (BC7), in [the input
note](../sessions/phases-6-to-11.md).

Phase 6 answers one question: **can the physics be rebuilt from registered terms, in the most modular structure,
before the library's foundations and the workbench are built on it?** Its gate is §8.1's.
§5.4.4 states [the kernel's design](../../../docs/design/kernel.md) as ruled.

True of the codebase today:

- **A model is a registered list of terms.** `physics/kernel.py` holds the records: terms add contributions to
  slots, and each slot is integrated once. `physics/registry.py` registers the six models, and no term names the
  backend (VER-65). A switch is a record in `io/switches.py`, the log branch's among them (`numerics.log_variables`).
- **3D runs in the benchmarks alone.** `numerics/measures.py` `PLANAR_3D` integrates on tetrahedra, each measure
  refuses a mesh of another dimension, and `mesh/adapter.py` `from_ngsolve` refuses a 3D mesh.
  `mesh/primitives.py` `mesh_cylinder_pore_3d` meshes the pore's fluid. `numerics/iterative.py` `SplitGmres` is
  NUM-22's solver, which no case file can choose. NUM-17's gates sample tetrahedra and `Measures.azimuthal_factor` restores NUM-27's
  factor, so `CoupledModel.solve` and `qoi.extract` run on the pore's 3D mesh (VER-84), `pnp-ns`'s five fields
  included (VER-87). VER-14's test builds its Stokes flow by hand, `stokes_flow` taking the mesh, the measure and the
  velocity space, and VER-86 calls it on a tetrahedral tube; `post/forces.py` writes `ngs.Id(2)`.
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

### WP6.01 to WP6.18 — delivered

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
| [WP6.18](wp6.18-the-flow-in-3d.md), the flow in 3D, 30 November | VER-86, VER-14's tube in 3D, at 1.7 × 10⁻⁴ against 10⁻³; VER-87, the charged pore against its 2D twin, 0.35 % and 0.71 % on every push and 0.12 % and 0.14 % under `slow` (RUL-6.18-1); `prototype/wp6.16-flow-3d` may go (BJ3) |

### The close

Delivered 30 November 2026 by `/np-ship phase 6`: the notes folded into `CHANGELOG.md`'s `[0.7.0]`, the registers
settled (REV-295 fixed; T3 and RUL-P6.19-4 hold their clauses), the [end-of-phase report](#end-of-phase-report),
measured again on the close's own tree, and `ci.yml`'s full run on the three platforms. Its merge takes `v0.7.0` alone.
Estimated at about 3 sessions, 2 to 3 agent hours and 4 touches.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 to 22, 24, 25 | The cleanup, the review, the guard numbers, the kernel, the 3D benchmarks, NUM-22's route, the registrar | **Settled**, 22 to 30 November 2026, by the author or by a package's plan before any run; the record holds the rows. 6 and 7 moved to Phase 7 (BC7) |
| 23 | Whether the flow in 3D is built, on WP6.16's price | **Settled by the author, 30 November 2026**: built, as WP6.18 (RUL-P6.19-1); the corrections in 3D not built (RUL-P6.19-2) |
| 26 | The flow's references in 3D | **Settled by the author, 30 November 2026** (RUL-P6.19-3): VER-14's profile on a 3D tube at its 10⁻³, and the small charged pore against its 2D twin |
| 27 | The twin's tolerance, argued from the 3D mesh's refinement; the tube's mesh and solver; which mesh runs on every push | **Settled, 30 November 2026**, before any run of the benchmarks. By [WP6.18's plan](wp6.18-the-flow-in-3d.md) (its D1, D2, D6): the tube 0.5 nm long, solved direct; the twin within 1 % in each current and 2 % in the flow rate with 0.5 nm on the wall, and half of each with 0.25 nm. By the author (RUL-6.18-1): the coarse mesh on every push, the fine one under `slow`. Built by WP6.18 (VER-86; VER-87) |
| 28 | The process items left open in Phase 6: REV-294, REV-295, REV-299 | **Settled by the author, 30 November 2026** (RUL-P6.19-4): REV-294 and REV-299 fixed in this amendment; REV-295 the author's setting, set before the close and fixed |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Merges; tags a session cannot push | Each package | The session dispatches `tag.yml` and prints the commands |
| The rulings on the 3D solve's measures, the solver's scope, the 3D pore's size and the flow in 3D | WP6.15 to WP6.18 | **Ruled**, 29 and 30 November 2026 (§8.2.64 BN1; §8.2.65 BO1; §8.2.66 BP1; RUL-P6.19-1); the record holds the rows |
| A ruling, if WP6.18's tube misses VER-14's 10⁻³ in a regime on the finest mesh the machine reaches | WP6.18 | **Not needed**: the tube holds 10⁻³ in both regimes, at 1.7 × 10⁻⁴ at worst (VER-86) |
| "Require branches to be up to date before merging" on `main`'s ruleset (§8.2.67 BQ7; REV-295) | Before the close | **Set** before the close: the ruleset requires `CI result` under the strict policy; REV-295 fixed |
| The prototypes' branches deleted: `prototype/wp6.09-kernel` now, `prototype/wp6.16-flow-3d` after WP6.18 merges (BJ3) | After the merges | Both packages have merged; at the close both branches were still on `origin`, and the author has deleted both since |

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
   and REV-299, fixed, and REV-295, the author's setting, fixed at the close (RUL-P6.19-4).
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
    refinement, NUM-26's two routes agreeing in 3D. Met by WP6.18: the tube at 4.1 × 10⁻⁵ and 1.7 × 10⁻⁴ (VER-86);
    the twin within 1 % and 2 % with 0.5 nm on the wall, at 0.35 % and 0.71 % at worst, and within 0.5 % and 1 %
    with 0.25 nm, at 0.12 % and 0.14 % (VER-87), the routes within 3 × 10⁻¹⁵.

## End-of-phase report

Measured on the close's own tree, 30 November 2026: `370ce6d` for the push gate and for [run 46469920601](https://github.com/willemsk/nanopnp/actions/runs/46469920601) of `ci.yml`, dispatched
with `full: true`, whose `src/`, `tests/` and `data/` are the final tree's. The 3D benchmarks, the walks and the two
scripts named below ran in the close's session (4 CPUs, one BLAS thread a process; its host moved during the session
to `linux-x86_64/AVX512_SPR`). A number that runs on this tree was run again; a number only a record holds (the
prototype on its own branch, a session's reading, a package's cost) names its record and says so.

- **The three platforms** (criterion 1; [run 46469920601](https://github.com/willemsk/nanopnp/actions/runs/46469920601), `full: true`: Tiers 1 and 2 with `--nightly` and the `slow` tests, on
  ubuntu, macOS and Windows, Python 3.11 to 3.14, each leg ending with `nanopnp gui --selftest`):

  | Leg | `slow` tests | Tiers 1 and 2, `--nightly` | Self-test | Job |
  |---|---|---|---|---|
  | ubuntu, 3.11 | 26 passed, 1,244 s | 1,987 passed, 142 skipped, 625 s | passed | 31 min |
  | ubuntu, 3.12 | 26 passed, 1,768 s | 1,987 passed, 142 skipped, 881 s | passed | 44 min |
  | ubuntu, 3.13 | 26 passed, 2,068 s | 1,987 passed, 142 skipped, 1,019 s | passed | 51 min |
  | ubuntu, 3.14 | 26 passed, 1,311 s | 1,987 passed, 142 skipped, 690 s | passed | 33 min |
  | macOS, 3.11 | 26 passed, 1,875 s | 1,981 passed, 148 skipped, 919 s | passed | 47 min |
  | macOS, 3.12 | 26 passed, 3,949 s | 1,981 passed, 148 skipped, 1,020 s | passed | 83 min |
  | macOS, 3.13 | 26 passed, 4,570 s | 1,981 passed, 148 skipped, 1,145 s | passed | 95 min |
  | macOS, 3.14, in run 46475075072 | 26 passed, 4,997 s | 1,981 passed, 148 skipped, 1,082 s | passed | 101 min |
  | Windows, 3.11 | 20 passed, 6 skipped, 2,577 s | 1,966 passed, 163 skipped, 1,463 s | passed | 67 min |
  | Windows, 3.12 | 20 passed, 6 skipped, 2,693 s | 1,966 passed, 163 skipped, 1,516 s | passed | 70 min |
  | Windows, 3.13 | 20 passed, 6 skipped, 2,696 s | 1,966 passed, 163 skipped, 1,540 s | passed | 71 min |
  | Windows, 3.14 | 20 passed, 6 skipped, 2,606 s | 1,966 passed, 163 skipped, 1,511 s | passed | 69 min |

  The macOS leg on Python 3.14 never started in the run's first attempt: no hosted runner took it ("The job was not
  acquired by Runner of type hosted even after multiple attempts", in a queue GitHub annotated as short of macOS arm64
  capacity), and it was cancelled after 101 minutes with no step run, which made the run's conclusion `failure`. The
  run's second attempt, which re-ran that leg alone on the same commit, was cancelled at 21:32 UTC, five minutes in,
  before its tests ended, by the session that started it, once it found the release run below. The close merged at 17:35 UTC, 27 minutes into the first attempt, before any leg had ended,
  where AZ8 has `/np-ship phase` stop until every leg is `success`, and the repository tagged `v0.7.0` on the merge
  (REV-p660-2). Before it published the Release, `release.yml`'s gate,
  [run 46475075072](https://github.com/willemsk/nanopnp/actions/runs/46475075072), ran the same twelve legs, `full:
  true`, on the merged head `459e082`, whose `src/`, `tests/` and `data/` are `370ce6d`'s, and all twelve passed, macOS
  on Python 3.14 among them (job 142047281827). Each skip is one a clause allows: on
  every leg VER-78's 142 screen tests, as no platform leg installs a browser and VER-78 requires one only under
  `gate.sh run` and the pull requests' tier-1 leg; on macOS and Windows the six guard walks, held in
  `linux-x86_64/X86_V3` alone (BI1); on Windows VAL-06's 17 tests, as `apbs-binary` publishes no Windows wheel
  (`NANOPNP_REQUIRE_APBS=0`), and four peak-memory checks that read `resource`, POSIX alone. The self-test meshed the
  unit square and served the shipped renderer on every leg that ran.

- **Number stability** (VER-62; criteria 2 and 3). The largest relative drift of each of the seven walks: here,
  `pytest --nightly -n 4` over the walks' eight files (37 passed, 229 s), and in the full run's Python 3.14 legs, macOS's
  from the release run:

  | Walk | Here, `linux-x86_64/AVX512_SPR` | ubuntu 3.14, `linux-x86_64/X86_V3` | macOS 3.14, `darwin-arm64/ASIMDDP`, run 46475075072 | Windows 3.14, `win32-AMD64/X86_V3` |
  |---|---|---|---|---|
  | Example 01 | same mesh, 1.650 × 10⁻¹³ (`eof_m3_s`) | same mesh, 1.650 × 10⁻¹³ (`eof_m3_s`) | mesh moved, 3.329 × 10⁻¹⁴ (`eof_m3_s`) | mesh moved, 2.000 × 10⁻¹³ (`eof_m3_s`) |
  | Example 02, classical | same mesh, 3.593 × 10⁻¹⁶ (`conductance_S`) | same mesh, 1.684 × 10⁻¹⁶ (`currents_A[Cl-]`) | mesh moved, 9.432 × 10⁻¹⁶ (`currents_A[Na+]`) | mesh moved, 1.417 × 10⁻¹⁵ (`eof_m3_s`) |
  | Example 02, ePNP-NS | same mesh, 1.123 × 10⁻¹⁶ (`currents_A[Cl-]`) | same mesh, 4.493 × 10⁻¹⁶ (`currents_A[Cl-]`) | mesh moved, 8.986 × 10⁻¹⁶ (`currents_A[Cl-]`) | mesh moved, 1.426 × 10⁻¹⁵ (`eof_m3_s`) |
  | Example 03, charged | same mesh, 4.049 × 10⁻¹⁶ (`point-0.currents_A[Na+]`) | same mesh, 6.892 × 10⁻¹⁶ (`point-0.conductance_S`) | same mesh, 2.301 × 10⁻¹⁶ (`point-0.currents_A[Cl-]`) | same mesh, 6.007 × 10⁻¹⁶ (`point-3.conductance_S`) |
  | Example 07 | same mesh, 4.471 × 10⁻¹⁵ (`currents_A[Na+]`) | same mesh, 5.713 × 10⁻¹⁵ (`currents_A[Na+]`) | mesh moved, 8.234 × 10⁻¹⁵ (`currents_A[Cl-]`) | mesh moved, 4.968 × 10⁻¹⁵ (`currents_A[Na+]`) |
  | 2WCD, charged | mesh moved, 2.911 × 10⁻¹² (`currents_A[Cl-]`) | same mesh, 2.899 × 10⁻¹² (`currents_A[Cl-]`) | mesh moved, 2.899 × 10⁻¹² (`currents_A[Cl-]`) | mesh moved, 2.920 × 10⁻¹² (`currents_A[Cl-]`) |
  | 2WCD, shell | mesh moved, 5.159 × 10⁻⁵ (`currents_A[Cl-]`) | same mesh, 1.346 × 10⁻¹² (`currents_A[Cl-]`) | mesh moved, 7.450 × 10⁻⁶ (`currents_A[Na+]`) | mesh moved, 7.625 × 10⁻⁶ (`currents_A[Na+]`) |

  Over the eleven legs of run 46469920601 that ran, and the release run's macOS 3.14 leg, the largest drift of a walk
  in the same mesh is 2.899 × 10⁻¹² (2WCD charged, ubuntu), against 10⁻⁸, and in a moved mesh 7.625 × 10⁻⁶ (2WCD
  shell, Windows), against 10⁻³ (each leg prints its table after its tests).

  Here the two 2WCD walks compare in the mesh-moved mode, against at most 10⁻³, because this host is not the golden's
  `X86_V3`, and the six guard walks skip; the full run's four ubuntu legs run them in `X86_V3`, in the same mesh. Over
  those legs the guard numbers drifted at most 6.727 × 10⁻¹⁶ (`reference`); on ubuntu 3.14, `variable_density` off
  2.246 × 10⁻¹⁶, `dielectric_gradient_forces` 1.778 × 10⁻¹⁶, `log_variables` 1.783 × 10⁻¹⁶, `reference`
  6.727 × 10⁻¹⁶, `supg` 2.264 × 10⁻¹⁶ and `inertia` off 3.566 × 10⁻¹⁶. At WP6.12 ([its plan](wp6.12-a-model-as-a-list-of-terms.md), on
  `linux-x86_64/X86_V3`), the walks drifted at most 2.898 × 10⁻¹² (2WCD charged) and the guard numbers per switch at
  most 6.73 × 10⁻¹⁶: `dielectric_gradient_forces` 1.8 × 10⁻¹⁶ (mode `none`), `log_variables` 1.8 × 10⁻¹⁶ (`none`),
  `reference` 6.7 × 10⁻¹⁶ (`reference`), `supg` 2.3 × 10⁻¹⁶ (`supg`), `variable_density` off 2.2 × 10⁻¹⁶ (`none`),
  `inertia` off 3.6 × 10⁻¹⁶ (`none`). No kernel package re-pinned a walk (WP6.10's D7; WP6.12's Outcome).
- **The prototype** (WP6.09; a record: it ran on `prototype/wp6.09-kernel` at `1b5f5e3`, not this tree;
  [its plan's Outcome](wp6.09-the-kernels-design.md)). On the thirteen stored walks its largest drift was 8.7 × 10⁻¹⁴
  on example 01, 2.9 × 10⁻¹² and 1.3 × 10⁻¹² on the two 2WCD walks, and at most 6.3 × 10⁻¹⁶ on the other ten, the
  guards' `reference` and `supg` among them; its operator matched the tree's within 2.1 × 10⁻¹⁶ on ten variants, and
  its control, the steric flux dropped, missed as it must. The author ruled the design in §8.2.62: five pieces, a
  term, a slot that sums its contributions and integrates once, a shared coefficient, a switch as a record and a model
  as a list of terms, the more modular structure before a held number (BL1, BL2), in three packages (BL3).
- **The kernel's terms** (`nanopnp.physics.coupled.COUPLED_TERMS`, now). Fifteen terms, each with the analytic case
  its `verified_by` names: Poisson, Steric flux, Advection, Momentum, Inertia, Velocity continuity, Body force,
  Pressure constraint and Sources VER-18; Nernst–Planck VER-16; Corrections VER-03; Stabilisation VER-42. Dielectric
  decrement, Variable density and Dielectric-gradient force state none and read `unverified` in a manifest
  (REV-6.17-2); their numbers are held by VER-80's guard walks and their Tier 1 tests. VER-81 tests the slots, VER-56
  the declared terms and VER-65 that no term names the backend. In the close's run of VER-85
  (`tests/tier2/test_installed_package.py`, 4 passed, 2.9 s) the fixture package registers one term, Extra migration:
  the pore's conductance is 1.473840 × 10⁻⁸ S against 1.5 times Maxwell–Hall's 1.476123 × 10⁻⁸ S, 0.155 %; the
  manifest names the package and the term's case, and `nanopnp env` lists it.
- **The 3D benchmarks** (now; each test alone under the scratch script `measure_one.py`, which records its wall time
  and the peak resident memory of its process tree, `--slow`, one BLAS thread):

  | Benchmark | Mesh | Size | Result | Bound | s | Peak GiB |
  |---|---|---|---|---|---|---|
  | VER-83, `maxh` 0.4, 0.2, 0.1 nm | VER-13's cylinder | 750, 6,829, 50,334 tetrahedra | errors 3.77 × 10⁻³, 4.59 × 10⁻⁴, 6.06 × 10⁻⁵; orders 2.86, 3.04 | order above 2.5 | 11.2 | 1.52 |
  | VER-84 `[coarse]`, `R/6` | VER-17's pore | 85,317 unknowns | 0.194 % from Maxwell–Hall; routes within 0 | 2 % | 18.4 | 0.54 |
  | VER-84 `[planned]`, `R/12` | VER-17's pore | 212,466 unknowns | 0.194 %; routes within 9.9 × 10⁻¹⁵ | 2 % | 59.9 | 1.18 |
  | VER-86 `[thick]`, `κa` 1 | VER-14's tube | 3,107 tetrahedra, 18,900 unknowns | profile 4.09 × 10⁻⁵ | 10⁻³ | 2.1 | 0.32 |
  | VER-86 `[thin]`, `κa` 10 | VER-14's tube | 31,366 tetrahedra, 164,150 unknowns | profile 1.72 × 10⁻⁴ | 10⁻³ | 17.8 | 2.24 |
  | VER-87 `[coarse]`, 0.5 nm wall | the charged pore | 82,093 unknowns | currents +0.304 % to +0.350 %, flow rate −0.711 % | 1 %, 2 % | 57.5 | 0.88 |
  | VER-87 `[fine]`, 0.25 nm wall | the charged pore | 255,246 unknowns | +0.109 % to +0.119 %, −0.140 % | 0.5 %, 1 % | 174.6 | 2.67 |

  VER-83's errors and orders are printed by the scratch script `ver83.py`, which repeats the test's loop, as the test
  logs nothing; VER-84 and VER-87 solve in 5 and 6 Newton iterations, and NUM-26's routes agree within
  2.7 × 10⁻¹⁵ in VER-87. The direct and the iterative step at `R/12` are records, as their measure scripts were not
  kept (WP6.14's D4; WP6.15's D6): the direct step took 51.46 s and 6.00 GiB against the marks of 10 s and 4 GiB
  ([WP6.14](wp6.14-the-pores-3d-mesh.md)); the iterative step 9.02 s (median of three), 0.64 GiB and 21 iterations,
  within 2.7 × 10⁻¹⁰ of the direct one ([WP6.15](wp6.15-the-iterative-solver.md)). VER-84 `[planned]` above runs that
  solver to convergence at `R/12`. The flow in 3D was priced by WP6.16's trial ([its plan](wp6.16-ver-17-on-a-3d-mesh.md)):
  one five-field step took 19.2 s and 1.29 GiB at `R/6`, 54.2 s and 3.12 GiB at `R/12`.
- **The reading** (criterion 4; `usage.py --reading`, records). The baseline was a median of 8,095 words over 18
  fresh windows ([the baseline](../sessions/reading-baseline.md)); the limit is 8,000 (AZ18), and WP6.03's cut read
  7,186. WP6.18's two implement windows read 6,998 and 9,287 words (pull request 658); of the windows recorded since
  WP6.08 most read 8,826 to 16,966, and WP6.06's, WP6.12's first and WP6.18's first stay under. The four files a
  package session starts with (`CLAUDE.md`, `core.md`, `np-implement/wp.md` and `SKILL.md`) hold 4,284 words now,
  3,246 at WP6.03's cut (`wc -w`). The close's session read 10,279 words before its first edit, a window the limit does
  not bind (AZ15).
- **The ground-up review** (BA13; criterion 9; [the review](../../../docs/project/ground-up-review.md) and §8.2.53). Its walk of
  259 rows kept 209, changed 22 now and 16 later, dropped 1, added 9 and left 2 out. Its 25 differences, by where the
  author's rulings put the work: kept 6 (GU-20 to GU-25; BC13, BC23, BC24), changed in Phase 6 8 (GU-01, GU-03, GU-04,
  GU-05, GU-07, GU-12, GU-13, GU-14), changed later 10 (GU-06, GU-08 to GU-11, GU-15 to GU-19), dropped 1 (GU-02,
  BC11).
- **The ragged-rim wall** (VER-48; criterion 10). VER-48's 24 draws (C7 and C8 walls tilted 12°, rounding 10⁻¹⁴ to
  10⁻¹⁰, four seeds) recover the axis within 3.9 × 10⁻¹¹ rad and 1.0 × 10⁻¹⁰ nm, against 10⁻⁶ (the scratch script
  `draws.py`, over the test's own draws, as the test logs nothing); 2WCD's channel axis lies 0.00732 nm from its ring
  axis (tilt 0.0418°, offset 0.00946 nm, straightness 0.01477 nm), the 0.0073 nm it pins. Both tests are Tier 1 and
  pass in every leg that ran of the close's run and in the release's run.
- **The orchestrator** (criterion 11; [WP6.05](wp6.05-the-orchestrator.md)). Its three facts: the commit gate runs in a
  helper (held); a helper cannot start its own (no `Agent` tool) and cannot put a question to the author (no
  `AskUserQuestion`), so the main session starts each helper and serves its questions (BD2). It carried WP6.06 to
  WP6.18 in 16 sessions, one a package but WP6.07 (two) and WP6.15 (three: its plan, its build and its carry), at 0.9
  to 4.0 agent hours and 2 to 7 touches a package; WP6.01 to WP6.05, before it, took 3 to 7 sessions, 1.8 to 5.4 agent
  hours and 8 to 24 touches each (the pull requests' **Measured** lines). The count behind the browser tests' path rule
  found 32 of the last 100 pushes skippable, against 34 ([the count](../sessions/browser-path-count.md)): no rule (BC15).
- **The cleanup's word counts** (`wc -w` in a UTF-8 locale; before and after from REV-272 and [WP6.02](wp6.02-the-cleanup-measure-audit-records.md)):

  | Record | Before | After the cleanup | Now |
  |---|---|---|---|
  | The review register | 61,248 | 20,690 | one file an item since BQ5: 315 files, 71,640 words |
  | The decisions page | 75,431 | 25,751 | built with the site since BQ6 |
  | `CLAUDE.md` | 2,342 | 1,497 | 1,898 |
  | `.claude/workflow/core.md` | 1,366 | 899 | 1,461 |
  | `.claude/skills/np-implement/wp.md` | 1,276 | 739 | 822 |
  | The four start files | 5,789 | 3,246 | 4,284 |

- **The registers** (criterion 8). The review register's 315 items (`docs/project/review/`): 236 `fixed`, 41
  `accepted`, 21 `deferred`, 10 `declined`, 4 `wontfix`, 3 `post-1.0`, none `open`; REV-p660-1 is this close's. REV-295 is fixed at the close, the
  author having set the up-to-date rule; REV-6.17-1 to REV-6.17-4 are deferred to Phase 7. `holds-now.yaml` holds 42
  rulings `open:`, each on Phase 7 or a later phase, the version 1.0 gate or a tool phase's round, and the records'
  `.holds.yaml` one, RUL-6.17-4, on Phase 7's plan; none waits on a Phase 6 package.
- **The push gate and CI.** `gate.sh run` passed on `370ce6d` in 444 s on four CPUs (`just land`). The pull requests of WP6.16 to WP6.18 took 535, 563 and 547 s of CI, their
  critical path the `tests (tier1)` job at 514 to 544 s.
- **The phase's cost** (the **Measured** lines of its pull requests; the close's own line is in its pull request):

  | Part | Sessions | Agent hours | Touches |
  |---|---|---|---|
  | WP6.01 to WP6.05, before the orchestrator | 25 | 13.8 | 66 |
  | WP6.06 to WP6.18, carried | 16 | 31.3 | 70 |
  | The phase plan and its four amendments | 11 | 3.6 | 30 |
  | **The phase** | **52** | **48.7** | **166** |

  The estimate after WP6.04 (§8.3) was 45 sessions, 36 to 67 agent hours and 75 touches for WP6.05 to WP6.18 and the
  close; WP6.05 to WP6.18 and three amendments took 28 sessions, 34.9 agent hours and 100 touches, before the close's
  own. The phase plan's first estimate was 90 sessions, 54 to 108 agent hours and 144 touches.

### Verdicts

1. **Met after the merge**: in [run 46469920601](https://github.com/willemsk/nanopnp/actions/runs/46469920601) eleven
   legs pass Tiers 1 and 2 with `--nightly` and the `slow` tests, and the self-test, each skip one a clause allows, and
   no runner took macOS 3.14; [run 46475075072](https://github.com/willemsk/nanopnp/actions/runs/46475075072), the
   release's gate on the merged head, passes all twelve. The close merged before its own run had ended (REV-p660-2).
2. **Met** here, on the eleven legs of the close's run and on the release run's macOS 3.14 leg: every walk in the same
   mesh within 10⁻⁸, at most 2.899 × 10⁻¹², and every walk in a moved mesh within 10⁻³, at most 7.625 × 10⁻⁶.
3. **Met** by WP6.10 and WP6.12: at most 2.898 × 10⁻¹², none re-pinned; VER-12 to VER-22, VER-31, VER-42 and VER-77
   pass in the full run.
4. **Met in part.** WP6.18's first helper window read 6,998 words, its second 9,287, and most helpers' windows since
   WP6.08 read over 8,000, where the limit binds every helper that implements (BD3). As the criterion says, the
   cleanup continues: REV-p660-1 carries it to Phase 7's plan.
5. **Met** by §8.2.62.
6. **Met** by WP6.17 (VER-85), run again here.
7. **Met**: VER-61 and VER-65 pass in the full run; no cycle or backend subpackage went to the author.
8. **Met**: each row the phase owns is `fixed` or ruled, REV-295 fixed at the close.
9. **Met** by §8.2.53.
10. **Met** on the three platforms by the full run, at 3.9 × 10⁻¹¹ rad here.
11. **Met**: the table above and each pull request's **Measured** lines.
12. **Met** by WP6.08; held in `X86_V3` by the full run's four ubuntu legs, at most 6.727 × 10⁻¹⁶.
13. **Met**: orders 2.86 and 3.04 against 2.5, here and in the full run.
14. **Met**: 0.194 % on `R/6` and `R/12`, here and in the full run.
15. **Met**: the flow built, the corrections not (RUL-P6.19-1, RUL-P6.19-2).
16. **Met** by WP6.15, a record (above).
17. **Met**: the tube at 4.09 × 10⁻⁵ and 1.72 × 10⁻⁴; the twin at 0.350 % and 0.711 % on the coarse mesh and 0.119 %
    and 0.140 % on the fine one; the routes within 2.7 × 10⁻¹⁵.
